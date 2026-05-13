# core/suspicious.py
import json
import re

class SuspiciousWordDetector:
    def __init__(self, dictionary_path="data/dictionaries/suspicious_words.json"):
        self.dictionary_path = dictionary_path
        self.suspicious_words = self._load_dictionary()
    
    def _load_dictionary(self):
        """Load suspicious words from JSON file"""
        try:
            with open(self.dictionary_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            # Default dictionary
            return {
                "malware": ["ransomware", "trojan", "backdoor", "virus", "malware"],
                "financial": ["bitcoin", "password", "account", "credit card", "ssn"],
                "threats": ["kill", "bomb", "attack", "threat", "weapon"]
            }
    
    def detect_suspicious_words(self, text):
        """Detect suspicious words in text"""
        findings = {}
        
        for category, words in self.suspicious_words.items():
            found_words = []
            for word in words:
                if re.search(r'\b' + re.escape(word) + r'\b', text, re.IGNORECASE):
                    found_words.append(word)
            
            if found_words:
                findings[category] = found_words
        
        return findings