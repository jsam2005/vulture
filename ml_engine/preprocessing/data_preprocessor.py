"""
Data preprocessing for ML models
"""
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
import pickle
import os


class DataPreprocessor:
    """Preprocess network data for ML training"""
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.is_fitted = False
    
    def load_dataset(self, filepath):
        """Load dataset (CSV format expected)"""
        print(f"Loading dataset from {filepath}")
        df = pd.read_csv(filepath)
        return df
    
    def preprocess(self, df, target_column='label'):
        """Preprocess dataset"""
        # Handle missing values
        df = df.fillna(0)
        
        # Separate features and target
        if target_column in df.columns:
            y = df[target_column]
            X = df.drop(columns=[target_column])
        else:
            X = df
            y = None
        
        # Encode categorical columns
        categorical_cols = X.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            le = LabelEncoder()
            X[col] = le.fit_transform(X[col].astype(str))
        
        # Convert to numeric
        X = X.select_dtypes(include=[np.number])
        
        # Normalize features
        if not self.is_fitted:
            X_scaled = self.scaler.fit_transform(X)
            self.is_fitted = True
        else:
            X_scaled = self.scaler.transform(X)
        
        # Encode labels if provided
        if y is not None:
            if y.dtype == 'object':
                y_encoded = self.label_encoder.fit_transform(y)
            else:
                y_encoded = y
            return X_scaled, y_encoded, X.columns.tolist()
        
        return X_scaled, None, X.columns.tolist()
    
    def save_preprocessor(self, filepath):
        """Save preprocessor for later use"""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'wb') as f:
            pickle.dump({
                'scaler': self.scaler,
                'label_encoder': self.label_encoder,
                'is_fitted': self.is_fitted
            }, f)
        print(f"Preprocessor saved to {filepath}")
    
    def load_preprocessor(self, filepath):
        """Load saved preprocessor"""
        with open(filepath, 'rb') as f:
            data = pickle.load(f)
            self.scaler = data['scaler']
            self.label_encoder = data['label_encoder']
            self.is_fitted = data['is_fitted']
        print(f"Preprocessor loaded from {filepath}")

