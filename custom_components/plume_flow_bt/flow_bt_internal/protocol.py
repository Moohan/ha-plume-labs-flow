"""Protocol utilities for decoding Flow 2 data packets."""

import struct
from datetime import datetime
from typing import Optional


def decode_live_data(data: bytes) -> dict:
    """Decode all available sensor values from live data packet.

    Args:
        data: 20-byte live data packet

    Returns:
        Dictionary of sensor readings
    """
    if len(data) != 20:
        return {}

    try:
        # PM2.5 is at offset 8-11
        pm25 = struct.unpack("<f", data[8:12])[0]

        # Based on typical BLE air sensor layouts, other metrics often follow
        # but since Flow 2 is proprietary, we use placeholders until
        # verified by the user.
        return {
            "pm25": pm25,
            # Placeholder values - these need verification from raw dumps
            "pm1": None,
            "pm10": None,
            "no2": None,
            "voc": None,
            "temperature": None,
            "humidity": None,
        }
    except struct.error:
        return {}


def decode_history_timestamp(data: bytes, offset: int = 0) -> Optional[datetime]:
    """Decode timestamp from history packet.

    Args:
        data: History data packet
        offset: Byte offset to start reading from

    Returns:
        Datetime object, or None if decoding fails
    """
    if len(data) < offset + 4:
        return None

    try:
        timestamp = struct.unpack("<I", data[offset : offset + 4])[0]
        return datetime.fromtimestamp(timestamp)
    except (struct.error, ValueError, OSError):
        return None
def decode_history_records(data: bytes) -> list[dict]:
    """Decode a batch of history records.

    Args:
        data: Batch of history data bytes

    Returns:
        List of decoded record dictionaries
    """
    records = []
    # Based on PROTOCOL.md, records are ~13-15 bytes each starting with 4-byte TS
    # We iterate and look for valid timestamps
    offset = 1  # Skip header byte
    while offset + 13 <= len(data):
        ts = decode_history_timestamp(data, offset)
        if ts:
            # For now, we only extract TS and use placeholder for data
            # until exact record structure is confirmed.
            records.append({
                "timestamp": ts.isoformat(),
                "pm25": struct.unpack("<f", data[offset+4 : offset+8])[0] if offset+8 <= len(data) else None
            })
            offset += 13 # Assume 13 byte record
        else:
            offset += 1

    return records
