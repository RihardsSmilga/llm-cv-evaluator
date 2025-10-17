Compare the Job Description (JD) and the CV you received, and output a structured JSON exactly in this format:

{
"match_score": 0-100,
"summary": "Īss apraksts, cik labi CV atbilst JD.",
"strengths": [
"Galvenās prasmes/pieredze no CV, kas atbilst JD"
],
"missing_requirements": [
"Svarīgas JD prasības, kas CV nav redzamas"
],
"verdict": "strong match | possible match | not a match"
}

Instructions:

1. Read the Job Description between ---BEGIN JOB DESCRIPTION--- and ---END JOB DESCRIPTION---.
2. Read the CV between ---BEGIN CV X--- and ---END CV X---.
3. Determine which skills, experiences, or qualifications match the job description.
4. Identify the missing requirements from the job description.
5. Give a match score from 0 to a 100 based on the overall suitability.
6. Give a short summary.
7. Provide the requirements missing from the candidate's CV.
8. Provide a verdict - is the candidate a strong match, a possible match or not a match at all.
7. Output exactly **valid JSON** with all keys as shown above. Do not add extra text outside the JSON.

Use the input JD and CV exactly as provided.
