#!/usr/bin/env python3
"""
Test script to verify the config fix works correctly.
This script tests that:
1. Config can be imported without errors (import-time validation removed)
2. Development config works without environment variables
3. Production config validates at runtime when init_app is called
"""
import os
import sys

# Clear any production environment variables for testing
os.environ.pop('SECRET_KEY', None)
os.environ.pop('DATABASE_URL', None)
os.environ['FLASK_ENV'] = 'development'

print("=" * 60)
print("Testing Config Fix")
print("=" * 60)

# Test 1: Import should work without errors
print("\n[Test 1] Importing config module...")
try:
    from config.config import config, ProductionConfig, DevelopmentConfig
    print("✓ SUCCESS: Config imported without errors")
    print("  This confirms import-time validation has been removed!")
except Exception as e:
    print(f"✗ FAILED: {e}")
    sys.exit(1)

# Test 2: Development app should work without environment variables
print("\n[Test 2] Creating development app without env vars...")
try:
    from app import create_app
    app = create_app('development')
    print("✓ SUCCESS: Development app created successfully")
    print(f"  - Config: {app.config['SQLALCHEMY_DATABASE_URI']}")
except Exception as e:
    print(f"✗ FAILED: {e}")
    sys.exit(1)

# Test 3: Production config should fail validation at runtime
print("\n[Test 3] Testing production config validation...")
try:
    app = create_app('production')
    print("✗ FAILED: Production app should have raised ValueError")
    sys.exit(1)
except ValueError as e:
    error_msg = str(e)
    if "SECRET_KEY" in error_msg or "DATABASE_URL" in error_msg:
        print("✓ SUCCESS: Production config validates at runtime")
        print(f"  - Correctly raised: {error_msg}")
    else:
        print(f"✗ FAILED: Wrong error: {error_msg}")
        sys.exit(1)
except Exception as e:
    print(f"✗ FAILED: Unexpected error: {e}")
    sys.exit(1)

# Test 4: Production config should work with env vars
print("\n[Test 4] Testing production config with env vars...")
os.environ['SECRET_KEY'] = 'test-secret-key'
os.environ['DATABASE_URL'] = 'sqlite:///test.db'
try:
    app = create_app('production')
    print("✓ SUCCESS: Production app works with environment variables")
    print(f"  - Database: {app.config['SQLALCHEMY_DATABASE_URI']}")
except Exception as e:
    print(f"✗ FAILED: {e}")
    sys.exit(1)

print("\n" + "=" * 60)
print("All tests passed! ✓")
print("=" * 60)
print("\nThe fix successfully:")
print("  1. Removes import-time validation errors")
print("  2. Allows development mode without env vars")
print("  3. Validates production config at runtime")
print("  4. Works correctly when env vars are provided")
