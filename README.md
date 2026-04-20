# AI-Based Resume Analyzer using AWS

This project automatically analyzes resumes uploaded to Amazon S3.

## AWS Services Used
- Amazon S3
- AWS Lambda
- Amazon Textract
- Amazon Comprehend
- Amazon DynamoDB
- Amazon SNS

## Workflow
1. Upload PDF resume to S3
2. Lambda triggers automatically
3. Textract extracts text
4. Comprehend identifies entities and skills
5. Resume is compared with target role keywords
6. Result stored in DynamoDB
7. SNS sends email notification

## Sample Result
- Match Percentage: 66%
- Matched Skills: AWS, EC2, S3, Lambda, Terraform, Linux
- Missing Skills: CloudWatch, Python, Docker