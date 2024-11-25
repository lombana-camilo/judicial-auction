import re

def clean_court_name(name):
    """
    This function cleans the court name to make it consistent for matching.
    - Converts to uppercase
    - Removes extra spaces
    - Standardizes common abbreviations and variations
    - Removes diacritical marks (accents, etc.)
    - Removes leading zeros from court numbers
    - Removes 'D.C.' or 'DC' to improve matching
    """
    # Convert to uppercase
    name = name.upper()

    # Replace specific common variations and abbreviations
    name = name.replace("MÚLTIPLE", "MULTIPLE")
    name = name.replace("DE BOGOTÁ", "DE BOGOTA")

    # Standardize "DEL CIRCUITO" and "CIRCUITO" to be treated the same
    name = name.replace(" DEL CIRCUITO", " CIRCUITO")
    name = name.replace("CIRCUITO", " CIRCUITO")  # Normalize spacing

    
    # Remove leading zeros from court numbers (for example, "06" -> "6")
    name = re.sub(r'\b0+(\d)', r'\1', name)

    # Remove any diacritical marks (accents)
    name = re.sub(r'[áàäâã]', 'a', name)
    name = re.sub(r'[éèëê]', 'e', name)
    name = re.sub(r'[íìïî]', 'i', name)
    name = re.sub(r'[óòöôõ]', 'o', name)
    name = re.sub(r'[úùüû]', 'u', name)

    # Remove 'D.C.' or 'DC' from the name for comparison
    name = name.replace("D.C.", "")
    name = name.replace("D.C", "")
    name = name.replace("DC", "").strip()

    # Clean any extra spaces
    name = re.sub(r'\s+', ' ', name).strip()

    return name
