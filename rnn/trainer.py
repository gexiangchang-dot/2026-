import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import os
from config import Config
from .preprocessor import TextPreprocessor
from .model import SiameseRNN, AttentionRNN

class MatchDataset(Dataset):
    def __init__(self, lost_texts, found_texts, labels):
        self.lost_texts = torch.LongTensor(lost_texts)
        self.found_texts = torch.LongTensor(found_texts)
        self.labels = torch.FloatTensor(labels)
        
    def __len__(self):
        return len(self.labels)
    
    def __getitem__(self, idx):
        return self.lost_texts[idx], self.found_texts[idx], self.labels[idx]

class RNNTrainer:
    def __init__(self, config=Config.RNN_CONFIG):
        self.config = config
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        print(f"Using device: {self.device}")
        
        self.preprocessor = TextPreprocessor(
            max_vocab_size=50000,
            min_freq=2
        )
        
        self.model = None
        self.optimizer = None
        self.criterion = nn.BCELoss()
        
    def prepare_data(self, lost_items, found_items, labels):
        all_texts = lost_items + found_items
        self.preprocessor.build_vocab(all_texts)
        
        max_length = self.config['max_seq_length']
        
        lost_sequences = np.array([self.preprocessor.text_to_sequence(text, max_length) for text in lost_items])
        found_sequences = np.array([self.preprocessor.text_to_sequence(text, max_length) for text in found_items])
        
        return lost_sequences, found_sequences, np.array(labels)
    
    def create_model(self, vocab_size, model_type='siamese'):
        if model_type == 'siamese':
            self.model = SiameseRNN(vocab_size, self.config)
        elif model_type == 'attention':
            self.model = AttentionRNN(vocab_size, self.config)
        else:
            raise ValueError(f"Unknown model type: {model_type}")
        
        self.model.to(self.device)
        self.optimizer = optim.Adam(self.model.parameters(), lr=self.config['learning_rate'])
        
        print(f"Model created: {model_type}")
        print(f"Total parameters: {sum(p.numel() for p in self.model.parameters())}")
        
    def train_epoch(self, train_loader):
        self.model.train()
        total_loss = 0
        correct = 0
        total = 0
        
        for batch_idx, (lost_texts, found_texts, labels) in enumerate(train_loader):
            lost_texts = lost_texts.to(self.device)
            found_texts = found_texts.to(self.device)
            labels = labels.to(self.device)
            
            self.optimizer.zero_grad()
            
            outputs = self.model(lost_texts, found_texts)
            loss = self.criterion(outputs.squeeze(), labels)
            
            loss.backward()
            torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
            self.optimizer.step()
            
            total_loss += loss.item()
            predicted = (outputs.squeeze() > 0.5).float()
            correct += (predicted == labels).sum().item()
            total += labels.size(0)
        
        avg_loss = total_loss / len(train_loader)
        accuracy = correct / total
        
        return avg_loss, accuracy
    
    def evaluate(self, test_loader):
        self.model.eval()
        total_loss = 0
        all_predictions = []
        all_labels = []
        
        with torch.no_grad():
            for lost_texts, found_texts, labels in test_loader:
                lost_texts = lost_texts.to(self.device)
                found_texts = found_texts.to(self.device)
                labels = labels.to(self.device)
                
                outputs = self.model(lost_texts, found_texts)
                loss = self.criterion(outputs.squeeze(), labels)
                
                total_loss += loss.item()
                predicted = (outputs.squeeze() > 0.5).float()
                
                all_predictions.extend(predicted.cpu().numpy())
                all_labels.extend(labels.cpu().numpy())
        
        avg_loss = total_loss / len(test_loader)
        
        all_predictions = np.array(all_predictions)
        all_labels = np.array(all_labels)
        
        accuracy = accuracy_score(all_labels, all_predictions)
        precision = precision_score(all_labels, all_predictions, zero_division=0)
        recall = recall_score(all_labels, all_predictions, zero_division=0)
        f1 = f1_score(all_labels, all_predictions, zero_division=0)
        
        return avg_loss, accuracy, precision, recall, f1
    
    def train(self, lost_items, found_items, labels, model_type='siamese'):
        lost_sequences, found_sequences, labels = self.prepare_data(lost_items, found_items, labels)
        
        vocab_size = self.preprocessor.vocab_size
        self.create_model(vocab_size, model_type)
        
        X_lost_train, X_lost_test, X_found_train, X_found_test, y_train, y_test = train_test_split(
            lost_sequences, found_sequences, labels,
            test_size=0.2, random_state=42, stratify=labels
        )
        
        train_dataset = MatchDataset(X_lost_train, X_found_train, y_train)
        test_dataset = MatchDataset(X_lost_test, X_found_test, y_test)
        
        train_loader = DataLoader(
            train_dataset,
            batch_size=self.config['batch_size'],
            shuffle=True
        )
        
        test_loader = DataLoader(
            test_dataset,
            batch_size=self.config['batch_size'],
            shuffle=False
        )
        
        best_f1 = 0
        patience = 5
        patience_counter = 0
        
        print("\nStarting training...")
        print(f"Training samples: {len(train_dataset)}")
        print(f"Test samples: {len(test_dataset)}")
        print(f"Epochs: {self.config['epochs']}\n")
        
        for epoch in range(self.config['epochs']):
            train_loss, train_acc = self.train_epoch(train_loader)
            test_loss, test_acc, precision, recall, f1 = self.evaluate(test_loader)
            
            print(f"Epoch [{epoch+1}/{self.config['epochs']}]")
            print(f"Train Loss: {train_loss:.4f}, Train Acc: {train_acc:.4f}")
            print(f"Test Loss: {test_loss:.4f}, Test Acc: {test_acc:.4f}")
            print(f"Precision: {precision:.4f}, Recall: {recall:.4f}, F1: {f1:.4f}\n")
            
            if f1 > best_f1:
                best_f1 = f1
                patience_counter = 0
                self.save_model('best_model.pth')
                print(f"New best model saved! F1: {f1:.4f}\n")
            else:
                patience_counter += 1
            
            if patience_counter >= patience:
                print(f"Early stopping at epoch {epoch+1}")
                break
        
        print(f"Training completed. Best F1: {best_f1:.4f}")
        
    def save_model(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        torch.save({
            'model_state_dict': self.model.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'config': self.config,
            'vocab_size': self.preprocessor.vocab_size
        }, path)
        print(f"Model saved to {path}")
    
    def load_model(self, path, model_type='siamese'):
        checkpoint = torch.load(path, map_location=self.device)
        self.config = checkpoint['config']
        vocab_size = checkpoint['vocab_size']
        
        self.create_model(vocab_size, model_type)
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.optimizer.load_state_dict(checkpoint['optimizer_state_dict'])
        
        print(f"Model loaded from {path}")
        
    def predict(self, lost_text, found_text):
        self.model.eval()
        
        max_length = self.config['max_seq_length']
        lost_seq = self.preprocessor.text_to_sequence(lost_text, max_length)
        found_seq = self.preprocessor.text_to_sequence(found_text, max_length)
        
        lost_tensor = torch.LongTensor([lost_seq]).to(self.device)
        found_tensor = torch.LongTensor([found_seq]).to(self.device)
        
        with torch.no_grad():
            similarity = self.model(lost_tensor, found_tensor)
        
        return similarity.item()
    
    def batch_predict(self, lost_text, found_texts):
        self.model.eval()
        
        max_length = self.config['max_seq_length']
        lost_seq = self.preprocessor.text_to_sequence(lost_text, max_length)
        
        found_sequences = [self.preprocessor.text_to_sequence(text, max_length) for text in found_texts]
        
        lost_tensor = torch.LongTensor([lost_seq] * len(found_sequences)).to(self.device)
        found_tensor = torch.LongTensor(found_sequences).to(self.device)
        
        with torch.no_grad():
            similarities = self.model(lost_tensor, found_tensor)
        
        return similarities.squeeze().cpu().numpy()
