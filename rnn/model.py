import torch
import torch.nn as nn
import torch.nn.functional as F
from config import Config

class RNNEncoder(nn.Module):
    def __init__(self, vocab_size, embedding_dim, hidden_dim, num_layers, dropout, bidirectional):
        super(RNNEncoder, self).__init__()
        self.embedding = nn.Embedding(vocab_size, embedding_dim, padding_idx=0)
        self.lstm = nn.LSTM(
            embedding_dim,
            hidden_dim,
            num_layers=num_layers,
            dropout=dropout if num_layers > 1 else 0,
            bidirectional=bidirectional,
            batch_first=True
        )
        self.dropout = nn.Dropout(dropout)
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        self.bidirectional = bidirectional
        
    def forward(self, x, lengths=None):
        embedded = self.dropout(self.embedding(x))
        
        if lengths is not None:
            packed = nn.utils.rnn.pack_padded_sequence(
                embedded, lengths, batch_first=True, enforce_sorted=False
            )
            output, (hidden, cell) = self.lstm(packed)
            output, _ = nn.utils.rnn.pad_packed_sequence(output, batch_first=True)
        else:
            output, (hidden, cell) = self.lstm(embedded)
        
        if self.bidirectional:
            hidden = torch.cat([hidden[-2], hidden[-1]], dim=1)
        else:
            hidden = hidden[-1]
        
        return output, hidden

class SiameseRNN(nn.Module):
    def __init__(self, vocab_size, config):
        super(SiameseRNN, self).__init__()
        self.encoder = RNNEncoder(
            vocab_size=vocab_size,
            embedding_dim=config['embedding_dim'],
            hidden_dim=config['hidden_dim'],
            num_layers=config['num_layers'],
            dropout=config['dropout'],
            bidirectional=config['bidirectional']
        )
        
        output_dim = config['hidden_dim'] * 2 if config['bidirectional'] else config['hidden_dim']
        
        self.classifier = nn.Sequential(
            nn.Linear(output_dim * 2, 512),
            nn.ReLU(),
            nn.Dropout(config['dropout']),
            nn.Linear(512, 256),
            nn.ReLU(),
            nn.Dropout(config['dropout']),
            nn.Linear(256, 1),
            nn.Sigmoid()
        )
        
    def forward(self, text1, text2, lengths1=None, lengths2=None):
        _, encoded1 = self.encoder(text1, lengths1)
        _, encoded2 = self.encoder(text2, lengths2)
        
        combined = torch.cat([encoded1, encoded2], dim=1)
        similarity = self.classifier(combined)
        
        return similarity
    
    def encode(self, text, lengths=None):
        _, encoded = self.encoder(text, lengths)
        return encoded

class AttentionRNN(nn.Module):
    def __init__(self, vocab_size, config):
        super(AttentionRNN, self).__init__()
        self.encoder = RNNEncoder(
            vocab_size=vocab_size,
            embedding_dim=config['embedding_dim'],
            hidden_dim=config['hidden_dim'],
            num_layers=config['num_layers'],
            dropout=config['dropout'],
            bidirectional=config['bidirectional']
        )
        
        hidden_dim = config['hidden_dim'] * 2 if config['bidirectional'] else config['hidden_dim']
        
        self.attention = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.Tanh(),
            nn.Linear(hidden_dim // 2, 1)
        )
        
        self.classifier = nn.Sequential(
            nn.Linear(hidden_dim * 2, 512),
            nn.ReLU(),
            nn.Dropout(config['dropout']),
            nn.Linear(512, 256),
            nn.ReLU(),
            nn.Dropout(config['dropout']),
            nn.Linear(256, 1),
            nn.Sigmoid()
        )
        
    def forward(self, text1, text2, lengths1=None, lengths2=None):
        output1, hidden1 = self.encoder(text1, lengths1)
        output2, hidden2 = self.encoder(text2, lengths2)
        
        attn_weights1 = self.attention(output1)
        attn_weights1 = F.softmax(attn_weights1, dim=1)
        context1 = torch.sum(attn_weights1 * output1, dim=1)
        
        attn_weights2 = self.attention(output2)
        attn_weights2 = F.softmax(attn_weights2, dim=1)
        context2 = torch.sum(attn_weights2 * output2, dim=1)
        
        combined = torch.cat([context1, context2], dim=1)
        similarity = self.classifier(combined)
        
        return similarity
