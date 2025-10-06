import base64
from typing import List, Optional

import pydicom
from pydicom.filebase import DicomBytesIO
from sqlalchemy.orm import Session

from src.database import models, schema


class DicomService:
    """Service class for managing DICOM files and CT scans."""

    def save_dicom_data(self, db: Session, base64_data: str) -> models.CTScan:
        """Save DICOM data from base64 string to database."""
        # Decode base64 data
        dicom_bytes = base64.b64decode(base64_data)

        # Parse DICOM file to extract patient ID
        dicom_file = pydicom.dcmread(DicomBytesIO(dicom_bytes))
        patient_id = getattr(dicom_file, "PatientID", "UNKNOWN")

        # Create CT scan record
        ct_scan = models.CTScan(patient_id=patient_id, dicom_blob=dicom_bytes)

        db.add(ct_scan)
        db.commit()
        db.refresh(ct_scan)

        return ct_scan

    def get_patient_scans(self, db: Session, patient_id: str) -> List[models.CTScan]:
        """Retrieve all CT scans for a specific patient."""
        return (
            db.query(models.CTScan).filter(models.CTScan.patient_id == patient_id).all()
        )

    def get_scan_by_id(self, db: Session, scan_id: int) -> Optional[models.CTScan]:
        """Retrieve a specific CT scan by ID."""
        return db.query(models.CTScan).filter(models.CTScan.id == scan_id).first()

    def delete_scan(self, db: Session, scan_id: int) -> bool:
        """Delete a CT scan by ID."""
        scan = self.get_scan_by_id(db, scan_id)
        if scan:
            db.delete(scan)
            db.commit()
            return True
        return False

    def get_patient_scan_count(self, db: Session, patient_id: str) -> int:
        """Get the count of scans for a specific patient."""
        return (
            db.query(models.CTScan)
            .filter(models.CTScan.patient_id == patient_id)
            .count()
        )
