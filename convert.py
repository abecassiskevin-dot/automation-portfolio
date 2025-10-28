import pdfkit

with open('cv.txt', 'r') as f:
    cv_content = f.read()

pdfkit.from_string(cv_content, 'cv.pdf')
