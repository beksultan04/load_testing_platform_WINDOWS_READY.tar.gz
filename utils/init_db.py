#!/usr/bin/env python3
"""
Database initialization script
"""

import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from core.config import settings
from core.models import Base, Profile, ProxyPool


async def init_database():
    """Инициализация базы данных"""
    
    print("Initializing database...")
    
    # Create async engine
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=False
    )
    
    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    print("✓ Database tables created")
    
    # Create session
    async_session = sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False
    )
    
    async with async_session() as session:
        # Add sample proxy pool
        print("Adding sample proxy pool...")
        
        sample_proxies = [
            ProxyPool(
                proxy_url=f"http://user:pass@proxy{i}.example.com:8080",
                proxy_type="mobile" if i % 2 == 0 else "residential",
                country="RU",
                city="Moscow",
                is_active=True,
                is_assigned=False
            )
            for i in range(1, 11)
        ]
        
        session.add_all(sample_proxies)
        await session.commit()
        
        print(f"✓ Added {len(sample_proxies)} sample proxies")
    
    await engine.dispose()
    print("✓ Database initialization completed")


async def reset_database():
    """Полная очистка и пересоздание базы данных"""
    
    print("⚠️  WARNING: This will delete all data!")
    confirm = input("Type 'yes' to continue: ")
    
    if confirm.lower() != 'yes':
        print("Aborted")
        return
    
    print("Resetting database...")
    
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=False
    )
    
    # Drop all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    
    print("✓ Tables dropped")
    
    # Recreate
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    print("✓ Tables recreated")
    
    await engine.dispose()
    print("✓ Database reset completed")


async def show_stats():
    """Показать статистику базы данных"""
    
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=False
    )
    
    async_session = sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False
    )
    
    async with async_session() as session:
        from sqlalchemy import select, func
        
        # Count profiles
        profile_count = await session.scalar(select(func.count(Profile.id)))
        
        # Count proxies
        proxy_count = await session.scalar(select(func.count(ProxyPool.id)))
        active_proxies = await session.scalar(
            select(func.count(ProxyPool.id)).where(ProxyPool.is_active == True)
        )
        
        print("\n=== Database Statistics ===")
        print(f"Profiles: {profile_count or 0}")
        print(f"Proxies: {proxy_count or 0} (Active: {active_proxies or 0})")
        print("=" * 30)
    
    await engine.dispose()


def main():
    """Main menu"""
    
    print("=" * 60)
    print("Load Testing Platform - Database Management")
    print("=" * 60)
    print()
    print("1. Initialize database (first time setup)")
    print("2. Reset database (WARNING: deletes all data)")
    print("3. Show database statistics")
    print("4. Exit")
    print()
    
    choice = input("Select option (1-4): ")
    
    if choice == "1":
        asyncio.run(init_database())
    elif choice == "2":
        asyncio.run(reset_database())
    elif choice == "3":
        asyncio.run(show_stats())
    elif choice == "4":
        print("Goodbye!")
    else:
        print("Invalid choice")


if __name__ == "__main__":
    main()
