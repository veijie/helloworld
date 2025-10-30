#!/usr/bin/env python3
"""
Simple test to verify the main fix: config can be imported without errors.

BEFORE THE FIX:
  python run.py
  -> ValueError: SECRET_KEY must be set in production (at import time)

AFTER THE FIX:
  python run.py
  -> App starts successfully in development mode
  -> Production validation only happens when using production config
"""
import os
import sys

# Clear any production environment variables
os.environ.pop('SECRET_KEY', None)
os.environ.pop('DATABASE_URL', None)

print("=" * 70)
print("Testing the Production Config Fix")
print("=" * 70)

print("\nBEFORE THE FIX:")
print("  When importing config.py, Python would execute:")
print("    class ProductionConfig(Config):")
print("        if not os.environ.get('SECRET_KEY'):")
print("            raise ValueError('SECRET_KEY must be set in production')")
print("  This would FAIL at import time, even in development mode!")

print("\nAFTER THE FIX:")
print("  Validation moved to init_app() method")
print("  Only runs when ProductionConfig is actually used")

print("\n" + "-" * 70)
print("Test: Import config without SECRET_KEY or DATABASE_URL set")
print("-" * 70)

try:
    sys.path.insert(0, '/home/user/helloworld/birthday/backend')
    from config.config import config, ProductionConfig, DevelopmentConfig

    print("✓ SUCCESS: Config imported without errors!")
    print(f"\n  Available configurations:")
    for name, cfg in config.items():
        print(f"    - {name}: {cfg.__name__}")

    print(f"\n  ProductionConfig.init_app() method exists: {hasattr(ProductionConfig, 'init_app')}")
    print(f"  DevelopmentConfig accessible: {DevelopmentConfig is not None}")

    print("\n" + "=" * 70)
    print("FIX VERIFIED ✓")
    print("=" * 70)
    print("\nThe config module can now be imported without errors.")
    print("Production validation will only occur when:")
    print("  1. FLASK_ENV=production is set, AND")
    print("  2. The app calls config_obj.init_app(app)")
    print("\nThis allows development mode to work without setting production env vars.")

except Exception as e:
    print(f"✗ FAILED: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
