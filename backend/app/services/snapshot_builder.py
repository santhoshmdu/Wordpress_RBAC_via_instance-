from sqlalchemy.orm import Session
from app.models.content import ContentItem, ContentState
from app.models.snapshot import Snapshot, SnapshotStatus
import json
import hashlib
import os
from datetime import datetime

SNAPSHOT_DIR = "c:/xampp/htdocs/RBAC/snapshots"

def create_snapshot(db: Session, user: any):
    # 1. Fetch all APPROVED content
    contents = db.query(ContentItem).filter(ContentItem.current_state == ContentState.APPROVED).all()
    
    export_data = []
    for c in contents:
        export_data.append({
            "id": c.id,
            "title": c.title,
            "slug": c.slug,
            "body": c.body,
            "frontmatter": c.frontmatter,
            "author": c.author_user_id
        })
        
    # 2. Serialize
    json_content = json.dumps(export_data, sort_keys=True, default=str)
    
    # 3. Calculate Checksum (ID)
    sha = hashlib.sha256(json_content.encode('utf-8')).hexdigest()
    
    # 4. Save file
    if not os.path.exists(SNAPSHOT_DIR):
        os.makedirs(SNAPSHOT_DIR)
        
    file_path = os.path.join(SNAPSHOT_DIR, f"{sha}.json")
    with open(file_path, "w") as f:
        f.write(json_content)
        
    # 5. Create DB Record
    # Check if exists
    existing = db.query(Snapshot).filter(Snapshot.id == sha).first()
    if existing:
        return existing
        
    snapshot = Snapshot(
        id=sha,
        storage_path=file_path,
        status=SnapshotStatus.CREATED,
        created_by_user_id=user.id
    )
    db.add(snapshot)
    db.commit()
    db.refresh(snapshot)
    return snapshot
