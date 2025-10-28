# -*- coding: utf-8 -*-

import re
import json
import PyPDF2

def extract_text_from_pdf(pdf_path):
    """
    Extrait le texte d'un fichier PDF.

    :param pdf_path: Chemin vers le fichier PDF.
    :return: Le texte extrait du PDF.
    """
    try:
        with open(pdf_path, 'rb') as f:
            pdf_reader = PyPDF2.PdfReader(f)
            text = ""
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text
        return text
    except FileNotFoundError:
        print(f"Erreur : Le fichier {pdf_path} n'a pas été trouvé.")
        return None
    except Exception as e:
        print(f"Erreur lors de la lecture du PDF : {e}")
        return None

def extract_skills(text):
    """
    Extrait les compétences, les outils, les certifications et les années d'expérience à partir du texte.

    :param text: Le texte à analyser.
    :return: Un dictionnaire contenant les informations extraites.
    """
    skills = {
        "candidate_name": "",
        "technical_skills": [],
        "tools": [],
        "certifications": [],
        "years_experience": {}
    }

    # Extraction du nom du candidat
    lines = text.strip().split('\n')
    if lines:
        first_line = lines[0].strip()
        name_parts = re.split(r'\s{2,}|[\t]', first_line)
        skills["candidate_name"] = " ".join(name_parts[:2])

    # Listes de mots-clés
    technical_skills_keywords = ["Python", "Java", "JavaScript", "C++", "SQL"]
    tools_keywords = ["Excel", "Power BI", "SAP", "Salesforce", "Tableau"]
    certifications_keywords = ["PMP", "AWS Certified Developer", "AWS Certified", "Azure", "Google Cloud"]

    # Nettoyer le texte
    clean_text = re.sub(r'[\n\t]', ' ', text)
    clean_text = re.sub(r'\s+', ' ', clean_text)

    def find_keywords(keywords, text_block):
        found = []
        # Trier les mots-clés par longueur décroissante
        keywords.sort(key=len, reverse=True)
        processed_text = text_block.lower()

        for keyword in keywords:
            # Gérer les limites de mots pour les mots-clés comme C++
            escaped_keyword = re.escape(keyword.lower())
            prefix = r'\b' if keyword[0].isalnum() else r'(?<!\w)'
            suffix = r'\b' if keyword[-1].isalnum() else r'(?!\w)'
            pattern = prefix + escaped_keyword + suffix

            if re.search(pattern, processed_text):
                found.append(keyword)
                # Supprimer le mot-clé trouvé pour éviter les correspondances de sous-chaînes
                processed_text = re.sub(pattern, '', processed_text)

        return sorted(found)

    skills["technical_skills"] = find_keywords(technical_skills_keywords, clean_text)
    skills["tools"] = find_keywords(tools_keywords, clean_text)
    skills["certifications"] = find_keywords(certifications_keywords, clean_text)

    # Retirer "AWS Certified" si "AWS Certified Developer" est présent
    if "AWS Certified Developer" in skills["certifications"] and "AWS Certified" in skills["certifications"]:
        skills["certifications"].remove("AWS Certified")

    # Extraire les années d'expérience
    for skill in technical_skills_keywords:
        experience_pattern = re.compile(re.escape(skill) + r'\s*\((\d+\s*ans?)\)', re.IGNORECASE)
        match = experience_pattern.search(text)
        if match and skill in skills["technical_skills"]:
            experience_text = match.group(1)
            skills["years_experience"][skill] = re.sub(r'\s+', ' ', experience_text).strip()

    return skills


def extract_skills_from_pdf(pdf_path):
    """
    Extrait les compétences, les outils, les certifications et les années d'expérience d'un CV au format PDF.
    """
    text = extract_text_from_pdf(pdf_path)
    if text:
        extracted = extract_skills(text)
        if not any([extracted["technical_skills"], extracted["tools"], extracted["certifications"]]):
            print("Avertissement : Aucune compétence, aucun outil ou aucune certification n'a été trouvé.")
        return extracted
    return None

def main():
    """
    Fonction principale pour tester l'extraction de compétences à partir d'un exemple de CV.
    """
    pdf_path = 'cv.pdf'
    extracted_skills = extract_skills_from_pdf(pdf_path)
    if extracted_skills:
        print(json.dumps(extracted_skills, indent=4, ensure_ascii=False))

if __name__ == "__main__":
    main()
