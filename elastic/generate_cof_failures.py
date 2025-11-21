#!/usr/bin/env python3
"""
Quick script to generate COF transaction failure logs for mobile 7060334334
User UUID: 5837984
Transaction IDs: TXN976171, TXN976162, TXN976163, TXN976164
Reason: com.lazypay.cof.COFEligibilityException: User not on 30-day cycle
"""

from log_generator import LogGenerator

if __name__ == "__main__":
    print("=" * 70)
    print("🔴 COF Transaction Failure Log Generator")
    print("=" * 70)
    print("\nGenerating COF failure logs:")
    print("   Mobile: 7060334334 (+917060334334)")
    print("   UUID: 5837984")
    print("   Transaction IDs: TXN976171, TXN976162, TXN976163, TXN976164")
    print("   Error: com.lazypay.cof.COFEligibilityException: User not on 30-day cycle\n")
    
    try:
        # Create generator
        generator = LogGenerator()
        
        # Generate COF failures for mobile 7060334334 with specific transaction IDs
        # 4 failures matching the 4 predefined transaction IDs
        generator.generate_cof_failure_logs(
            mobile="+917060334334",
            num_failures=4,  # 4 failures with specific TXN IDs
            time_range_hours=12  # Spread across last 12 hours
        )
        
        print("\n✅ COF failure logs generated successfully!")
        print("\n📊 Specific Values Used:")
        print("   • User UUID: 5837984")
        print("   • Transaction IDs: TXN976171, TXN976162, TXN976163, TXN976164")
        print("\n📊 Search in Kibana:")
        print("   • By mobile: identifier:\"+917060334334\"")
        print("   • By UUID: user_id:\"5837984\"")
        print("   • By error: error_type:\"NOT_ON_30_DAY_CYCLE\"")
        print("   • By TXN ID: transaction_id:\"TXN976171\"")
        print("   • By operation: operation:\"CHECK_COF_ELIGIBILITY\"")
        print("   • By API: api_name:\"COF transaction\"")
        print("\n🌐 Kibana URL: http://localhost:5601")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

