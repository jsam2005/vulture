"""
Train multiple ML models for intrusion detection
"""
import os
import pickle
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix
import xgboost as xgb
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
import pandas as pd

from ml_engine.preprocessing.data_preprocessor import DataPreprocessor
from backend.config import settings


class ModelTrainer:
    """Train and evaluate multiple ML models"""
    
    def __init__(self):
        self.models = {}
        self.preprocessor = DataPreprocessor()
        self.model_path = settings.MODEL_PATH
        os.makedirs(self.model_path, exist_ok=True)
    
    def train_random_forest(self, X_train, y_train, X_test, y_test):
        """Train Random Forest model"""
        print("Training Random Forest...")
        model = RandomForestClassifier(
            n_estimators=100,
            max_depth=20,
            random_state=42,
            n_jobs=-1
        )
        model.fit(X_train, y_train)
        
        y_pred = model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        print(f"Random Forest Accuracy: {accuracy:.4f}")
        print(classification_report(y_test, y_pred))
        
        # Save model
        model_path = os.path.join(self.model_path, "random_forest.pkl")
        with open(model_path, 'wb') as f:
            pickle.dump(model, f)
        
        self.models['random_forest'] = model
        return model, accuracy
    
    def train_svm(self, X_train, y_train, X_test, y_test):
        """Train SVM model"""
        print("Training SVM...")
        # Use smaller sample for SVM (it's slower)
        sample_size = min(10000, len(X_train))
        indices = np.random.choice(len(X_train), sample_size, replace=False)
        X_train_sample = X_train[indices]
        y_train_sample = y_train[indices]
        
        model = SVC(kernel='rbf', probability=True, random_state=42)
        model.fit(X_train_sample, y_train_sample)
        
        y_pred = model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        print(f"SVM Accuracy: {accuracy:.4f}")
        print(classification_report(y_test, y_pred))
        
        # Save model
        model_path = os.path.join(self.model_path, "svm.pkl")
        with open(model_path, 'wb') as f:
            pickle.dump(model, f)
        
        self.models['svm'] = model
        return model, accuracy
    
    def train_xgboost(self, X_train, y_train, X_test, y_test):
        """Train XGBoost model"""
        print("Training XGBoost...")
        model = xgb.XGBClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            random_state=42
        )
        model.fit(X_train, y_train)
        
        y_pred = model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        print(f"XGBoost Accuracy: {accuracy:.4f}")
        print(classification_report(y_test, y_pred))
        
        # Save model
        model_path = os.path.join(self.model_path, "xgboost.pkl")
        model.save_model(model_path)
        
        self.models['xgboost'] = model
        return model, accuracy
    
    def train_lstm(self, X_train, y_train, X_test, y_test):
        """Train LSTM model"""
        print("Training LSTM...")
        
        # Reshape for LSTM (samples, timesteps, features)
        # For single packet classification, we use timesteps=1
        X_train_lstm = X_train.reshape(X_train.shape[0], 1, X_train.shape[1])
        X_test_lstm = X_test.reshape(X_test.shape[0], 1, X_test.shape[1])
        
        # One-hot encode labels
        num_classes = len(np.unique(y_train))
        y_train_categorical = keras.utils.to_categorical(y_train, num_classes)
        y_test_categorical = keras.utils.to_categorical(y_test, num_classes)
        
        model = Sequential([
            LSTM(50, return_sequences=True, input_shape=(1, X_train.shape[1])),
            Dropout(0.2),
            LSTM(50, return_sequences=False),
            Dropout(0.2),
            Dense(50, activation='relu'),
            Dense(num_classes, activation='softmax')
        ])
        
        model.compile(
            optimizer='adam',
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        model.fit(
            X_train_lstm, y_train_categorical,
            epochs=10,
            batch_size=32,
            validation_data=(X_test_lstm, y_test_categorical),
            verbose=1
        )
        
        # Evaluate
        y_pred_proba = model.predict(X_test_lstm)
        y_pred = np.argmax(y_pred_proba, axis=1)
        accuracy = accuracy_score(y_test, y_pred)
        print(f"LSTM Accuracy: {accuracy:.4f}")
        print(classification_report(y_test, y_pred))
        
        # Save model
        model_path = os.path.join(self.model_path, "lstm.h5")
        model.save(model_path)
        
        self.models['lstm'] = model
        return model, accuracy
    
    def train_all_models(self, dataset_path=None, X=None, y=None):
        """Train all models"""
        if dataset_path:
            # Load and preprocess dataset
            df = self.preprocessor.load_dataset(dataset_path)
            X, y, feature_names = self.preprocessor.preprocess(df)
        
        # Split data
        from sklearn.model_selection import train_test_split
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Save preprocessor
        preprocessor_path = os.path.join(self.model_path, "preprocessor.pkl")
        self.preprocessor.save_preprocessor(preprocessor_path)
        
        results = {}
        
        # Train models
        try:
            rf_model, rf_acc = self.train_random_forest(X_train, y_train, X_test, y_test)
            results['random_forest'] = rf_acc
        except Exception as e:
            print(f"Error training Random Forest: {e}")
        
        try:
            svm_model, svm_acc = self.train_svm(X_train, y_train, X_test, y_test)
            results['svm'] = svm_acc
        except Exception as e:
            print(f"Error training SVM: {e}")
        
        try:
            xgb_model, xgb_acc = self.train_xgboost(X_train, y_train, X_test, y_test)
            results['xgboost'] = xgb_acc
        except Exception as e:
            print(f"Error training XGBoost: {e}")
        
        try:
            lstm_model, lstm_acc = self.train_lstm(X_train, y_train, X_test, y_test)
            results['lstm'] = lstm_acc
        except Exception as e:
            print(f"Error training LSTM: {e}")
        
        # Print summary
        print("\n=== Training Summary ===")
        for model_name, accuracy in results.items():
            print(f"{model_name}: {accuracy:.4f}")
        
        # Select best model
        best_model = max(results, key=results.get)
        print(f"\nBest model: {best_model} with accuracy {results[best_model]:.4f}")
        
        return results


def create_sample_dataset():
    """Create a sample dataset for testing if no real dataset is available"""
    print("Creating sample dataset...")
    np.random.seed(42)
    
    n_samples = 10000
    n_features = 13
    
    # Generate synthetic features
    X = np.random.rand(n_samples, n_features)
    X[:, 0] = np.random.choice([1, 6, 17], n_samples)  # Protocol
    X[:, 1] = np.random.randint(40, 1500, n_samples)  # Packet size
    X[:, 2] = np.random.randint(1, 65535, n_samples)  # Source port
    X[:, 3] = np.random.randint(1, 65535, n_samples)  # Dest port
    
    # Generate labels (0=normal, 1=dos, 2=probe, 3=r2l, 4=u2r)
    # Simulate some attack patterns
    y = np.zeros(n_samples, dtype=int)
    
    # DoS: high packet rate, small packets
    dos_indices = np.random.choice(n_samples, int(0.2 * n_samples), replace=False)
    X[dos_indices, 1] = np.random.randint(40, 100, len(dos_indices))
    y[dos_indices] = 1
    
    # Probe: many connections to different ports
    probe_indices = np.random.choice(n_samples, int(0.15 * n_samples), replace=False)
    X[probe_indices, 3] = np.random.randint(1, 1024, len(probe_indices))
    y[probe_indices] = 2
    
    # R2L: unusual port combinations
    r2l_indices = np.random.choice(n_samples, int(0.1 * n_samples), replace=False)
    X[r2l_indices, 2] = np.random.randint(49152, 65535, len(r2l_indices))
    y[r2l_indices] = 3
    
    # U2R: very rare
    u2r_indices = np.random.choice(n_samples, int(0.05 * n_samples), replace=False)
    y[u2r_indices] = 4
    
    # Create DataFrame
    feature_names = [f'feature_{i}' for i in range(n_features)]
    df = pd.DataFrame(X, columns=feature_names)
    df['label'] = y
    
    # Map labels to names
    label_map = {0: 'normal', 1: 'dos', 2: 'probe', 3: 'r2l', 4: 'u2r'}
    df['label'] = df['label'].map(label_map)
    
    output_path = 'data/sample_dataset.csv'
    os.makedirs('data', exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Sample dataset created at {output_path}")
    return output_path


if __name__ == "__main__":
    trainer = ModelTrainer()
    
    # Check for demo dataset first, then NSL-KDD, then create sample
    dataset_path = "data/demo_dataset.csv"
    if not os.path.exists(dataset_path):
        dataset_path = "data/NSL-KDD.csv"
        if not os.path.exists(dataset_path):
            print("Dataset not found. Creating sample dataset...")
            dataset_path = create_sample_dataset()
    
    print(f"Using dataset: {dataset_path}")
    # Train all models
    trainer.train_all_models(dataset_path=dataset_path)

