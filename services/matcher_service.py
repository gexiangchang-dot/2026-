import os
import sys
import torch

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rnn.trainer import RNNTrainer
from config import Config

class RNNMatcher:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(RNNMatcher, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self.config = Config.RNN_CONFIG
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.trainer = None
        self.model_loaded = False
        self._initialized = True
        
        print(f"RNNMatcher initialized on device: {self.device}")
    
    def load_model(self, model_path='models/best_model.pth', vocab_path='models/vocab.pkl'):
        if self.model_loaded:
            return True
        
        try:
            self.trainer = RNNTrainer(self.config)
            
            if os.path.exists(vocab_path):
                self.trainer.preprocessor.load_vocab(vocab_path)
            
            if os.path.exists(model_path):
                self.trainer.load_model(model_path, model_type='siamese')
                self.model_loaded = True
                print("RNN model loaded successfully")
                return True
            else:
                print(f"Model file not found: {model_path}")
                return False
                
        except Exception as e:
            print(f"Error loading model: {str(e)}")
            return False
    
    def match(self, lost_text, found_text):
        if not self.model_loaded:
            print("Model not loaded. Please call load_model() first.")
            return 0.0
        
        try:
            similarity = self.trainer.predict(lost_text, found_text)
            return similarity
        except Exception as e:
            print(f"Error during matching: {str(e)}")
            return 0.0
    
    def batch_match(self, lost_text, found_texts, threshold=0.5):
        if not self.model_loaded:
            print("Model not loaded. Please call load_model() first.")
            return []
        
        try:
            similarities = self.trainer.batch_predict(lost_text, found_texts)
            
            results = []
            for idx, sim in enumerate(similarities):
                if sim >= threshold:
                    results.append({
                        'index': idx,
                        'similarity': float(sim),
                        'is_match': sim >= threshold
                    })
            
            results.sort(key=lambda x: x['similarity'], reverse=True)
            return results
            
        except Exception as e:
            print(f"Error during batch matching: {str(e)}")
            return []
    
    def is_loaded(self):
        return self.model_loaded

matcher = RNNMatcher()
