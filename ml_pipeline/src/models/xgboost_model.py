# XGBoost Model for F1 Race Predictions

from xgboost import XGBClassifier
from sklearn.model_selection import cross_val_score
import mlflow
import mlflow.xgboost
import numpy as np

class F1XGBoostModel:
    '''
    XGBoost model for predicting race winners
    '''
    
    def __init__(self, n_estimators=100, max_depth=6, learning_rate=0.1, random_state=42):
        self.model = XGBClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            learning_rate=learning_rate,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=random_state,
            use_label_encoder=False,
            eval_metric='logloss'
        )
        self.feature_importance = None
    
    def train(self, X_train, y_train, X_val=None, y_val=None):
        '''
        Train the XGBoost model
        
        Args:
            X_train: Training features
            y_train: Training labels
            X_val: Validation features (optional)
            y_val: Validation labels (optional)
        '''
        print("Training XGBoost model...")
        
        # Prepare evaluation set if validation data provided
        eval_set = [(X_train, y_train)]
        if X_val is not None and y_val is not None:
            eval_set.append((X_val, y_val))
        
        # Fit the model
        self.model.fit(
            X_train, 
            y_train,
            eval_set=eval_set,
            verbose=False
        )
        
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
        
        print("✅ XGBoost training complete!")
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
