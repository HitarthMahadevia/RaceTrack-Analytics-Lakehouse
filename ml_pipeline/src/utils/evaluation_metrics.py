# Model Evaluation Metrics

from sklearn.metrics import (
    accuracy_score, 
    precision_score, 
    recall_score, 
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report
)
import numpy as np
import pandas as pd

def evaluate_classification_model(y_true, y_pred, y_pred_proba=None):
    '''
    Calculate comprehensive evaluation metrics for classification
    
    Args:
        y_true: True labels
        y_pred: Predicted labels
        y_pred_proba: Predicted probabilities (optional)
    
    Returns:
        Dictionary of metrics
    '''
    
    metrics = {
        'accuracy': accuracy_score(y_true, y_pred),
        'precision': precision_score(y_true, y_pred, average='weighted', zero_division=0),
        'recall': recall_score(y_true, y_pred, average='weighted', zero_division=0),
        'f1_score': f1_score(y_true, y_pred, average='weighted', zero_division=0)
    }
    
    # Add ROC-AUC if probabilities provided
    if y_pred_proba is not None:
        try:
            # For binary classification
            if y_pred_proba.shape[1] == 2:
                metrics['roc_auc'] = roc_auc_score(y_true, y_pred_proba[:, 1])
            # For multi-class
            else:
                metrics['roc_auc'] = roc_auc_score(
                    y_true, 
                    y_pred_proba, 
                    multi_class='ovr',
                    average='weighted'
                )
        except:
            metrics['roc_auc'] = None
    
    # Confusion matrix
    metrics['confusion_matrix'] = confusion_matrix(y_true, y_pred).tolist()
    
    return metrics

def print_evaluation_report(y_true, y_pred, model_name="Model"):
    '''
    Print detailed evaluation report
    
    Args:
        y_true: True labels
        y_pred: Predicted labels
        model_name: Name of the model
    '''
    
    print(f"\n{'='*50}")
    print(f"{model_name} Evaluation Report")
    print(f"{'='*50}\n")
    
    # Classification report
    print(classification_report(y_true, y_pred, zero_division=0))
    
    # Confusion matrix
    print("\nConfusion Matrix:")
    print(confusion_matrix(y_true, y_pred))
    print(f"\n{'='*50}\n")

def compare_models(results_dict):
    '''
    Compare multiple models
    
    Args:
        results_dict: Dictionary of {model_name: metrics}
    
    Returns:
        DataFrame with comparison
    '''
    
    comparison_df = pd.DataFrame(results_dict).T
    comparison_df = comparison_df.sort_values('accuracy', ascending=False)
    
    return comparison_df

def calculate_top_k_accuracy(y_true, y_pred_proba, k=3):
    '''
    Calculate top-k accuracy (useful for podium predictions)
    
    Args:
        y_true: True labels
        y_pred_proba: Predicted probabilities
        k: Top k predictions to consider
    
    Returns:
        Top-k accuracy score
    '''
    
    top_k_preds = np.argsort(y_pred_proba, axis=1)[:, -k:]
    
    correct = 0
    for i, true_label in enumerate(y_true):
        if true_label in top_k_preds[i]:
            correct += 1
    
    return correct / len(y_true)
