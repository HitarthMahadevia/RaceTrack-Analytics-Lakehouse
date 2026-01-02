# Random Forest Model for F1 Race Predictions

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score
import mlflow
import mlflow.sklearn
import numpy as np

class F1RandomForestModel:
    '''
    Random Forest model for predicting race winners
    '''
    
    def __init__(self, n_estimators=100, max_depth=10, random_state=42):
        self.model = RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            min_samples_split=5,
            random_state=random_state,
            n_jobs=-1
        )
        self.feature_importance = None
    
    def train(self, X_train, y_train, X_val=None, y_val=None):
        '''
        Train the Random Forest model
        
        Args:
            X_train: Training features
            y_train: Training labels
            X_val: Validation features (optional)
            y_val: Validation labels (optional)
        '''
        print("Training Random Forest model...")
        
        # Fit the model
        self.model.fit(X_train, y_train)
        
        # Calculate feature importance
        self.feature_importance = dict(zip(
            X_train.columns,
            self.model.feature_importances_
        ))
        
        # Sort by importance
        self.feature_importance = dict(
            sorted(self.feature_importance.items(), 
                   key=lambda x: x[1], 
                   reverse=True)
        )
        
        print("✅ Random Forest training complete!")
        return self
    
    def predict(self, X):
        '''Predict race outcomes'''
        return self.model.predict(X)
    
    def predict_proba(self, X):
        '''Predict probabilities'''
        return self.model.predict_proba(X)
    
    def get_feature_importance(self, top_n=10):
        '''Get top N most important features'''
        if self.feature_importance is None:
            return None
        
        return dict(list(self.feature_importance.items())[:top_n])
    
    def cross_validate(self, X, y, cv=5):
        '''Perform cross-validation'''
        scores = cross_val_score(self.model, X, y, cv=cv, scoring='accuracy')
        return {
            'mean_score': scores.mean(),
            'std_score': scores.std(),
            'scores': scores
        }
