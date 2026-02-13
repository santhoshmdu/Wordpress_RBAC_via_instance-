"""
Script to reset and auto-create instances for all users based on their roles.
Run from backend directory: python reset_instances.py
"""
import sys
sys.path.insert(0, '.')

from sqlalchemy.orm import Session
from sqlalchemy import text
from app.database import SessionLocal, engine
from app.models import Instance, User, InstanceType, InstanceStatus
from app.services.workspace_service import create_workspace_db
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def reset_and_create_instances():
    db = SessionLocal()
    
    try:
        # 1. First delete related records (snapshots, deltas, etc.)
        logger.info("Cleaning up related records...")
        
        # Disable FK checks temporarily
        db.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        
        # Delete all instances
        logger.info("Deleting all existing instances...")
        deleted_count = db.execute(text("DELETE FROM instances"))
        db.commit()
        logger.info(f"Deleted instances")
        
        # Re-enable FK checks
        db.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        db.commit()
        
        # 2. Get all active users
        users = db.query(User).filter(User.status == "ACTIVE").all()
        logger.info(f"Found {len(users)} active users")
        
        # 3. Create instances for each user
        created_instances = []
        
        for user in users:
            user_id = user.id
            safe_user_id = "".join([c for c in user_id if c.isalnum() or c=='_' or c=='-'])
            db_name = f"rbac_db_{safe_user_id.replace('-', '_')}"
            base_url = f"http://localhost:8081/{safe_user_id}/"
            
            logger.info(f"Creating instance for user: {user.email} (ID: {user_id})")
            
            # Create database for user workspace
            try:
                create_workspace_db(db_name, base_url.rstrip('/'))
                logger.info(f"  - Database {db_name} created/updated")
            except Exception as e:
                logger.warning(f"  - Database creation warning: {e}")
            
            # Create instance record
            instance = Instance(
                id=user_id,
                instance_type=InstanceType.USER_WORKSPACE,
                owner_user_id=user_id,
                base_url=base_url,
                wp_database=db_name,
                status=InstanceStatus.ACTIVE
            )
            
            db.add(instance)
            created_instances.append({
                "user": user.email,
                "instance_id": user_id,
                "db_name": db_name,
                "url": base_url
            })
        
        # 4. Create MAIN_TEST instance
        logger.info("Creating MAIN_TEST instance...")
        main_test = Instance(
            id="main-test",
            instance_type=InstanceType.MAIN_TEST,
            owner_user_id=None,
            base_url="http://localhost:8081/main-test/",
            wp_database="rbac_db_main_test",
            status=InstanceStatus.ACTIVE
        )
        db.add(main_test)
        
        # 5. Create LIVE instance
        logger.info("Creating LIVE instance...")
        live = Instance(
            id="live",
            instance_type=InstanceType.LIVE,
            owner_user_id=None,
            base_url="http://localhost:8081/",
            wp_database="rbac_db",
            status=InstanceStatus.ACTIVE
        )
        db.add(live)
        
        db.commit()
        
        logger.info("\n" + "="*60)
        logger.info("INSTANCE CREATION COMPLETE")
        logger.info("="*60)
        
        logger.info(f"\nCreated {len(created_instances)} user workspace instances:")
        for inst in created_instances:
            logger.info(f"  - {inst['user']}")
            logger.info(f"    ID: {inst['instance_id']}")
            logger.info(f"    DB: {inst['db_name']}")
            logger.info(f"    URL: {inst['url']}")
        
        logger.info("\nSystem instances:")
        logger.info("  - MAIN_TEST: http://localhost:8081/main-test/")
        logger.info("  - LIVE: http://localhost:8081/")
        
        return created_instances
        
    except Exception as e:
        logger.error(f"Error: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    reset_and_create_instances()
