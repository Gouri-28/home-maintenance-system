from database import engine, SessionLocal
from models import Base, User, Service, UserRole
from auth import get_password_hash


def init_db():
    """Initialize database with tables and seed data"""
    
    # Create all tables
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✓ Tables created successfully")
    
    # Create session
    db = SessionLocal()
    
    try:
        # Check if admin already exists
        admin_exists = db.query(User).filter(User.username == "admin").first()
        
        if not admin_exists:
            print("\nSeeding initial data...")
            
            # Create admin user
            admin = User(
                username="admin",
                email="admin@maintenance.com",
                password=get_password_hash("admin123"),
                role=UserRole.ADMIN
            )
            db.add(admin)
            print("✓ Admin user created (email: admin@maintenance.com, password: admin123)")
            
            # Create sample customer
            customer = User(
                username="john_doe",
                email="john@example.com",
                password=get_password_hash("password123"),
                role=UserRole.CUSTOMER
            )
            db.add(customer)
            print("Sample customer created (email: john@example.com, password: password123)")
            
            # Create sample provider
            provider = User(
                username="mike_plumber",
                email="mike@example.com",
                password=get_password_hash("password123"),
                role=UserRole.PROVIDER
            )
            db.add(provider)
            print("✓ Sample provider created (email: mike@example.com, password: password123)")
            
            # Create services
            services = [
                Service(name="Plumbing", description="Professional plumbing services - leaks, installations, repairs", price=50.00),
                Service(name="Electrical Work", description="Licensed electrical services - wiring, fixtures, repairs", price=75.00),
                Service(name="AC Repair", description="Air conditioning repair and maintenance", price=80.00),
                Service(name="Carpentry", description="Custom carpentry and furniture repair", price=60.00),
                Service(name="Painting", description="Interior and exterior painting services", price=45.00),
                Service(name="Cleaning", description="Deep cleaning and regular maintenance", price=35.00),
            ]
            
            for service in services:
                db.add(service)
            
            print("✓ 6 services created")
            
            db.commit()
            print("\n Database initialized successfully!")
            print("\n" + "="*50)
            print("DEFAULT CREDENTIALS:")
            print("="*50)
            print("Admin:")
            print("  Email: admin@maintenance.com")
            print("  Password: admin123")
            print("\nCustomer:")
            print("  Email: john@example.com")
            print("  Password: password123")
            print("\nProvider:")
            print("  Email: mike@example.com")
            print("  Password: password123")
            print("="*50)
        else:
            print("Database already initialized. Skipping seed data.")
    
    except Exception as e:
        print(f"Error initializing database: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
