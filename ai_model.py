# ai_model.py
def analyze_threat(threat_data):
    threat = threat_data.lower()

    if "malware" in threat:
        return {
            "type": "Malware",
            "severity": "High",
            "recommendation": "Isolate affected systems and run AV scans."
        }

    elif "phishing" in threat or "suspicious" in threat:
        return {
            "type": "Phishing/Suspicious Activity",
            "severity": "Medium",
            "recommendation": "Verify source, avoid clicking links, and report the incident."
        }

    else:
        return {
            "type": "Unknown",
            "severity": "Low",
            "recommendation": "Monitor activity and update threat feeds."
        }