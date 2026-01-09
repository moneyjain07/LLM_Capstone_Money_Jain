def approve(applicant):
    dti = applicant["debt"] / applicant["income"]
    return dti < 0.3 and applicant["credit_score"] >= 650
