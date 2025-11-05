"""
FastAPI routes for Indian IT Stock Prediction
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, List
import pandas as pd
from datetime import datetime
import sys
from pathlib import Path

# Add parent to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from app.mcp_server.insights_generator import InsightsGenerator
from app.config import HISTORICAL_DATA_FILE, INDIAN_IT_STOCKS, SYMBOLS

# Create router
router = APIRouter()

# Initialize insights generator
insights_gen = InsightsGenerator()

# Pydantic models for request/response
class QueryRequest(BaseModel):
    query: str

class CompareRequest(BaseModel):
    symbols: Optional[List[str]] = None

class PredictionRequest(BaseModel):
    days: int = 30

# ============================================================================
# Health & Info Endpoints
# ============================================================================

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Indian IT Stock Predictor"
    }

@router.get("/companies")
async def get_companies():
    """Get list of tracked companies"""
    companies = [
        {
            "symbol": symbol,
            "name": info["name"],
            "sector": info["sector"],
            "exchange": info["exchange"],
            "currency": info["currency"]
        }
        for symbol, info in INDIAN_IT_STOCKS.items()
    ]
    
    return {
        "companies": companies,
        "total": len(companies)
    }

# ============================================================================
# AI Query Endpoint
# ============================================================================

@router.post("/query")
async def ai_query(request: QueryRequest):
    """
    AI-powered query endpoint
    Accepts natural language queries and returns insights
    """
    try:
        if not request.query:
            raise HTTPException(status_code=400, detail="No query provided")
        
        # Process query through insights generator
        result = insights_gen.process_query(request.query)
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# Technical Indicators
# ============================================================================

@router.get("/technical/{symbol}")
async def get_technical_indicators(symbol: str):
    """Get technical indicators for a specific symbol"""
    try:
        # Ensure symbol has .NS suffix
        if not symbol.endswith('.NS'):
            symbol = f"{symbol}.NS"
        
        result = insights_gen.get_technical_indicators(symbol)
        
        if 'error' in result:
            raise HTTPException(status_code=404, detail=result['error'])
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# Stock Data Endpoints
# ============================================================================

@router.get("/stock/{symbol}/current")
async def get_current_price(symbol: str):
    """Get current stock data"""
    try:
        if not symbol.endswith('.NS'):
            symbol = f"{symbol}.NS"
        
        # Load data
        if not HISTORICAL_DATA_FILE.exists():
            raise HTTPException(status_code=404, detail="No data available")
        
        df = pd.read_csv(HISTORICAL_DATA_FILE)
        df['Date'] = pd.to_datetime(df['Date'])
        
        # Get latest data for symbol
        stock_data = df[df['Symbol'] == symbol].sort_values('Date', ascending=False)
        
        if stock_data.empty:
            raise HTTPException(status_code=404, detail=f"No data found for {symbol}")
        
        latest = stock_data.iloc[0]
        
        return {
            "symbol": symbol,
            "company": INDIAN_IT_STOCKS.get(symbol, {}).get("name", symbol),
            "date": latest['Date'].strftime('%Y-%m-%d'),
            "open": float(latest['Open']),
            "high": float(latest['High']),
            "low": float(latest['Low']),
            "close": float(latest['Close']),
            "volume": int(latest['Volume']),
            "change": float(latest.get('Daily_Return', 0) * 100) if pd.notna(latest.get('Daily_Return')) else 0
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stock/{symbol}/historical")
async def get_historical_data(
    symbol: str,
    days: int = Query(default=90, ge=1, le=730)
):
    """Get historical stock data"""
    try:
        if not symbol.endswith('.NS'):
            symbol = f"{symbol}.NS"
        
        if not HISTORICAL_DATA_FILE.exists():
            raise HTTPException(status_code=404, detail="No data available")
        
        df = pd.read_csv(HISTORICAL_DATA_FILE)
        df['Date'] = pd.to_datetime(df['Date'])
        
        # Filter data
        stock_data = df[df['Symbol'] == symbol].sort_values('Date', ascending=False)
        stock_data = stock_data.head(days)
        
        if stock_data.empty:
            raise HTTPException(status_code=404, detail=f"No data found for {symbol}")
        
        # Convert to list of dicts
        historical = []
        for _, row in stock_data.iterrows():
            historical.append({
                "date": row['Date'].strftime('%Y-%m-%d'),
                "open": float(row['Open']),
                "high": float(row['High']),
                "low": float(row['Low']),
                "close": float(row['Close']),
                "volume": int(row['Volume'])
            })
        
        return {
            "symbol": symbol,
            "data": historical,
            "count": len(historical)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# Comparison & Performance
# ============================================================================

@router.post("/compare")
async def compare_stocks(request: CompareRequest):
    """Compare multiple stocks"""
    try:
        symbols = request.symbols if request.symbols else SYMBOLS
        
        # Ensure .NS suffix
        symbols = [s if s.endswith('.NS') else f"{s}.NS" for s in symbols]
        
        result = insights_gen.compare_companies(symbols)
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/performance")
async def get_performance(days: int = Query(default=30, ge=1, le=365)):
    """Get performance analysis"""
    try:
        result = insights_gen.get_performance_analysis(days)
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# Recommendations
# ============================================================================

@router.get("/recommendation/{symbol}")
async def get_recommendation(symbol: str):
    """Get buy/sell recommendation"""
    try:
        if not symbol.endswith('.NS'):
            symbol = f"{symbol}.NS"
        
        result = insights_gen.get_recommendation(symbol)
        
        if 'error' in result:
            raise HTTPException(status_code=404, detail=result['error'])
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# Prediction Endpoint (Placeholder)
# ============================================================================

@router.post("/predict/{symbol}")
async def predict_stock(symbol: str, request: PredictionRequest):
    """Predict future stock prices"""
    try:
        if not symbol.endswith('.NS'):
            symbol = f"{symbol}.NS"
        
        # This is a placeholder - implement your ML model here
        return {
            "symbol": symbol,
            "prediction_days": request.days,
            "message": "Prediction feature coming soon",
            "note": "ML model integration required"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))