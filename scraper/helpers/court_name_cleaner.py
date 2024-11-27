import re

class CourtNameCleaner:

    @staticmethod
    def clean(name: str) -> str:
        """
        Cleans the court name to standardize it for matching purposes.
        - Converts to uppercase
        - Removes extra spaces
        - Standardizes common abbreviations and variations
        - Removes diacritical marks (accents, etc.)
        - Removes leading zeros from court numbers
        - Handles specific replacements for common patterns
        """
        # Convert to uppercase
        name = name.upper()

        # Standardize leading zeros in court numbers (e.g., "076" -> "76")
        name = re.sub(r'\b0+(\d+)', r'\1', name)

        # Replace specific common variations and abbreviations
        replacements = {
            "Á": "A",
            "Ú":"U",
            "Ó":"O",
            "MULTIPLES": "MULTIPLE",
            "CAUSAS": "CAUSA",
            "COMPETENCIAS": "COMPETENCIA",
            "SENTENCIAS": "SENTENCIA",
            "PEQUEÑAS CAUSA Y COMPETENCIA": "PEQUEÑAS CAUSA COMPETENCIA",
            "DE BOGOTA": "BOGOTA",
            " - ": " ",  # Replace " - " with a space
        }

        for key, value in replacements.items():
            name = name.replace(key, value)

        # Standardize "DEL CIRCUITO" and "CIRCUITO" to be treated the same
        name = name.replace(" DEL CIRCUITO", " CIRCUITO")
        name = name.replace("CIRCUITO", " CIRCUITO")  # Normalize spacing

        # Remove diacritical marks (accents)
        name = re.sub(r'[áàäâã]', 'a', name)
        name = re.sub(r'[éèëê]', 'e', name)
        name = re.sub(r'[íìïî]', 'i', name)
        name = re.sub(r'[óòöôõ]', 'o', name)
        name = re.sub(r'[úùüû]', 'u', name)

        # Remove 'D.C.' or 'DC' for matching
        name = name.replace("D.C.", "")
        name = name.replace("D.C", "")
        name = name.replace("DC", "").strip()

        # Clean up extra spaces
        name = re.sub(r'\s+', ' ', name).strip()

        return name
