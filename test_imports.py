#!/usr/bin/env python3
"""Test script to check all imports"""

print("Testing imports...")

try:
    print("1. Testing rich...")
    from rich.console import Console
    print("   ✓ rich OK")
except Exception as e:
    print(f"   ✗ rich FAILED: {e}")

try:
    print("2. Testing pygame...")
    import os
    os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
    import pygame
    print("   ✓ pygame OK")
except Exception as e:
    print(f"   ✗ pygame FAILED: {e}")

try:
    print("3. Testing edge_tts...")
    import edge_tts
    print("   ✓ edge_tts OK")
except Exception as e:
    print(f"   ✗ edge_tts FAILED: {e}")

try:
    print("4. Testing questionary...")
    import questionary
    print("   ✓ questionary OK")
except Exception as e:
    print(f"   ✗ questionary FAILED: {e}")

try:
    print("5. Testing core.config...")
    from core.config import Config
    print("   ✓ core.config OK")
except Exception as e:
    print(f"   ✗ core.config FAILED: {e}")

try:
    print("6. Testing gateways.notion_gateway...")
    from gateways.notion_gateway import NotionGateway
    print("   ✓ gateways.notion_gateway OK")
except Exception as e:
    print(f"   ✗ gateways.notion_gateway FAILED: {e}")

try:
    print("7. Testing domains.bio_physio.workout.internal.database...")
    from domains.bio_physio.workout.internal.database import Database
    print("   ✓ Database OK")
except Exception as e:
    print(f"   ✗ Database FAILED: {e}")

try:
    print("8. Testing domains.bio_physio.workout.internal.engine...")
    from domains.bio_physio.workout.internal.engine import WorkoutEngine
    print("   ✓ WorkoutEngine OK")
except Exception as e:
    print(f"   ✗ WorkoutEngine FAILED: {e}")

print("\nAll import tests complete!")
