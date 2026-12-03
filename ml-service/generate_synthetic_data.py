#!/usr/bin/env python3
"""
Synthetic Data Generator for SCFDIP
Generates realistic user activity data with fatigue patterns
"""

from data_generator import generate_synthetic_data
import sys

if __name__ == '__main__':
    # Default: 10 users, 30 days
    num_users = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    days = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    
    print("=" * 60)
    print("🔄 SCFDIP Synthetic Data Generator")
    print("=" * 60)
    print(f"📊 Generating data for {num_users} users over {days} days...")
    print()
    
    try:
        total = generate_synthetic_data(num_users=num_users, days=days)
        print()
        print("=" * 60)
        print(f"✅ Successfully generated {total} activities!")
        print("=" * 60)
        print()
        print("💡 Next steps:")
        print("   1. Train the ML model: python -c 'from models import FatiguePredictor; p = FatiguePredictor(); p.train_model()'")
        print("   2. Start ML service: python app.py")
        print()
    except Exception as e:
        print()
        print("=" * 60)
        print(f"❌ Error generating data: {str(e)}")
        print("=" * 60)
        print()
        print("💡 Make sure:")
        print("   1. PostgreSQL is running")
        print("   2. Database 'scfdip' exists")
        print("   3. .env file is configured correctly")
        print("   4. Database migrations are run")
        print()
        sys.exit(1)

