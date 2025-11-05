from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime

# ==================== Request Models ====================

class QueryRequest(BaseModel):
    """Request model for natural language queries"""
    query: str = Field(..., description="Natural language query", min_length=1)
    
    class Config:
        schema_extra = {
            "example": {
                "query": "Show me Infosys's forecast for the next 10 days"
            }
        }

# ==================== Response Models ====================

class PredictionItem(BaseModel):
    """Individual prediction for a specific date"""
    date: str
    predicted_price: float

class PredictionData(BaseModel):
    """Prediction data container"""
    predictions: List[PredictionItem]
    current_price: float
    predicted_change: float

class MetricsData(BaseModel):
    """Technical metrics data"""
    current_price: float
    volume: int
    rsi: float
    macd: float
    volatility: float
    support: float
    resistance: float
    ma_7: float
    ma_21: float

class SignalData(BaseModel):
    """Trading signal data"""
    company: str
    signal: str
    confidence: float
    reasons: List[str]
    current_price: float
    target_price: float
    stop_loss: float
    metrics: Dict[str, Any]

class InsightsData(BaseModel):
    """AI-generated insights"""
    summary: str
    price_analysis: str
    technical_analysis: str
    investment_advice: str
    risk_level: str

class PredictionResponse(BaseModel):
    """Complete prediction response"""
    company: str
    predictions: PredictionData
    signal: SignalData
    insights: InsightsData
    timestamp: str

class ComparisonResponse(BaseModel):
    """Company comparison response"""
    companies: List[str]
    current_prices: List[float]
    predicted_changes: List[float]
    signals: List[str]
    rsi_values: List[float]
    volatility: List[float]
    recommendation: Dict[str, Any]
    analysis: str

class InsightsResponse(BaseModel):
    """Insights response"""
    company: str
    insights: InsightsData
    signal: SignalData
    timestamp: datetime

class PortfolioItem(BaseModel):
    """Individual portfolio allocation"""
    company: str
    allocation: float
    shares: int
    current_price: float
    predicted_return: float

class PortfolioResponse(BaseModel):
    """Portfolio recommendations response"""
    budget: float
    portfolio: List[PortfolioItem]
    total_predicted_return: float
    return_percentage: float
    recommendations: List[Dict[str, Any]]

class NaturalQueryResponse(BaseModel):
    """Natural language query response"""
    query: Optional[str] = None
    response: Optional[str] = None
    details: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    suggestion: Optional[str] = None

class CompanyListResponse(BaseModel):
    """List of available companies"""
    companies: List[str]
    total: int

class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    timestamp: str
    version: str
    service: Optional[str] = None

class HistoricalDataItem(BaseModel):
    """Single historical data point"""
    Date: str
    Open: float
    High: float
    Low: float
    Close: float
    Volume: int

class HistoricalDataResponse(BaseModel):
    """Historical data response"""
    company: str
    data: List[Dict[str, Any]]
    count: int