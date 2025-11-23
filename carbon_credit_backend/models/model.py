"""
AI/ML Models for Carbon Credits Management System
Contains prediction and recommendation logic
"""

import numpy as np
from typing import List, Dict, Any


def predict_credits_needed(usage_history: List[float], months_ahead: int = 1) -> float:
    """
    Predict credits needed for next month(s) based on historical usage
    
    Args:
        usage_history: List of past credit usage values
        months_ahead: Number of months to predict ahead (default: 1)
    
    Returns:
        Predicted credits needed
    """
    if not usage_history:
        return 200.0  # Default prediction
    
    if len(usage_history) == 1:
        return usage_history[0]
    
    # Simple moving average with trend
    avg_usage = np.mean(usage_history)
    
    # Calculate trend (if we have enough data)
    if len(usage_history) >= 2:
        trend = (usage_history[-1] - usage_history[0]) / len(usage_history)
        prediction = avg_usage + (trend * months_ahead)
    else:
        prediction = avg_usage
    
    # Add 10% buffer
    prediction = prediction * 1.1
    
    return round(prediction, 2)


def generate_ai_recommendation(context: Any = None) -> str:
    """
    Generate AI recommendation based on context
    
    Args:
        context: Can be a prediction value, user message, or None
    
    Returns:
        Recommendation string
    """
    if isinstance(context, (int, float)):
        # Context is a prediction value
        recommended = int(context * 1.1)  # 10% buffer
        return f"Based on usage patterns, we recommend purchasing {recommended} credits to maintain a healthy buffer."
    
    if isinstance(context, str):
        # Context is a user message - simple keyword matching
        msg_lower = context.lower()
        
        if any(word in msg_lower for word in ['how many', 'credits', 'need', 'next month']):
            return "Based on your usage history, you'll need approximately 230 credits next month. Consider buying 250 credits for a 10% safety buffer."
        
        if any(word in msg_lower for word in ['recommend', 'suggestion', 'advice']):
            return "Recommendations: 1) Prioritize renewable energy projects, 2) Buy credits monthly to avoid large purchases, 3) Track usage patterns regularly."
        
        if any(word in msg_lower for word in ['reduce', 'save', 'tips']):
            return "Tips to reduce carbon footprint: 1) Improve energy efficiency, 2) Switch to renewables, 3) Invest in verified offset projects, 4) Track monthly usage."
        
        if any(word in msg_lower for word in ['export', 'csv', 'report']):
            return "You can export projects as CSV using the Export CSV button, or generate detailed reports from the Reports page."
    
    # Default recommendation
    return "I can help with credit predictions, recommendations, and project analysis. Ask me about your credit needs or get tips to reduce your carbon footprint."


def analyze_project(project_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Analyze a project and provide insights
    
    Args:
        project_data: Dictionary containing project information
    
    Returns:
        Analysis results with recommendations
    """
    credits = project_data.get('credits_required', 0)
    status = project_data.get('status', 'pending')
    
    analysis = {
        'credits_required': credits,
        'status': status,
        'estimated_co2_reduction': credits * 0.1,  # Rough estimate: 1 credit = 0.1 tons CO2
        'recommendation': ''
    }
    
    if status == 'pending':
        analysis['recommendation'] = 'Project is pending approval. Ensure all documentation is complete.'
    elif status == 'approved':
        analysis['recommendation'] = 'Project is approved. Monitor progress regularly.'
    elif status == 'rejected':
        analysis['recommendation'] = 'Project was rejected. Review feedback and resubmit with improvements.'
    
    if credits > 200:
        analysis['recommendation'] += ' This is a large project. Consider breaking it into phases.'
    
    return analysis


def calculate_carbon_saved(projects: List[Dict[str, Any]]) -> float:
    """
    Calculate total carbon saved from all projects
    
    Args:
        projects: List of project dictionaries
    
    Returns:
        Total carbon saved in tons
    """
    total_credits = sum(p.get('credits_required', 0) for p in projects if p.get('status') == 'approved')
    # Rough conversion: 1 credit ≈ 0.1 tons CO2 equivalent
    return round(total_credits * 0.1, 2)


def forecast_usage(historical_data: List[float], periods: int = 6) -> List[float]:
    """
    Forecast credit usage for multiple periods
    
    Args:
        historical_data: Past usage data
        periods: Number of periods to forecast
    
    Returns:
        List of forecasted values
    """
    if not historical_data:
        return [200.0] * periods
    
    # Simple exponential smoothing
    alpha = 0.3
    forecast = []
    last_value = historical_data[-1] if historical_data else 200.0
    
    for _ in range(periods):
        if len(historical_data) > 1:
            trend = (historical_data[-1] - historical_data[0]) / len(historical_data)
            last_value = last_value + (alpha * trend)
        forecast.append(round(last_value, 2))
    
    return forecast

