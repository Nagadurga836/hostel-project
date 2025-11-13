#!/usr/bin/env python3
"""
Simple server startup script
"""
import os
import sys

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    import uvicorn
    
    print("🚀 Starting Hostel Management System API...")
    print("📍 Server will be available at: http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("🔍 Health Check: http://localhost:8000/health")
    print("\n⏳ Initializing database and starting server...\n")
    
    # Run the server
    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",  # Use localhost instead of 0.0.0.0
        port=8000,
        reload=True,
        log_level="info"
    )
