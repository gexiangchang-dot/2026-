import jieba
import pickle
import numpy as np
from collections import Counter
import re

class TextPreprocessor:
    def __init__(self, max_vocab_size=50000, min_freq=2):
        self.max_vocab_size = max_vocab_size
        self.min_freq = min_freq
        self.word2idx = {'<PAD>': 0, '<UNK>': 1}
        self.idx2word = {0: '<PAD>', 1: '<UNK>'}
        self.vocab_size = 2
        
    def clean_text(self, text):
        if not text:
            return ""
        text = str(text)
        text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9\s]', '', text)
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def tokenize(self, text):
        text = self.clean_text(text)
        if not text:
            return []
        tokens = jieba.lcut(text)
        return [token for token in tokens if token.strip()]
    
    def build_vocab(self, texts):
        all_tokens = []
        for text in texts:
            tokens = self.tokenize(text)
            all_tokens.extend(tokens)
        
        word_freq = Counter(all_tokens)
        
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        
        for word, freq in sorted_words:
            if freq >= self.min_freq and self.vocab_size < self.max_vocab_size:
                self.word2idx[word] = self.vocab_size
                self.idx2word[self.vocab_size] = word
                self.vocab_size += 1
        
        print(f"Vocabulary built with {self.vocab_size} words")
        return self.word2idx
    
    def text_to_sequence(self, text, max_length=100):
        tokens = self.tokenize(text)
        sequence = [self.word2idx.get(token, self.word2idx['<UNK>']) for token in tokens]
        
        if len(sequence) > max_length:
            sequence = sequence[:max_length]
        else:
            sequence = sequence + [self.word2idx['<PAD>']] * (max_length - len(sequence))
        
        return np.array(sequence)
    
    def sequences_to_text(self, sequences):
        texts = []
        for seq in sequences:
            tokens = [self.idx2word.get(idx, '<UNK>') for idx in seq if idx != self.word2idx['<PAD>']]
            texts.append(''.join(tokens))
        return texts
    
    def save_vocab(self, path):
        with open(path, 'wb') as f:
            pickle.dump({
                'word2idx': self.word2idx,
                'idx2word': self.idx2word,
                'vocab_size': self.vocab_size
            }, f)
    
    def load_vocab(self, path):
        with open(path, 'rb') as f:
            data = pickle.load(f)
            self.word2idx = data['word2idx']
            self.idx2word = data['idx2word']
            self.vocab_size = data['vocab_size']
        print(f"Vocabulary loaded with {self.vocab_size} words")
