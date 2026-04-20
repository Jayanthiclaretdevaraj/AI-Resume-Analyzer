import json
import boto3
import os

s3 = boto3.client('s3')
textract = boto3.client('textract')
comprehend = boto3.client('comprehend')
dynamodb = boto3.resource('dynamodb')
sns = boto3.client('sns')

table = dynamodb.Table(os.environ['TABLE_NAME'])

TARGET_ROLE_KEYWORDS = {
    "Cloud Engineer": [
        "aws", "ec2", "s3", "lambda", "cloudwatch",
        "terraform", "python", "docker", "linux"
    ],
    "Data Scientist": [
        "python", "machine learning", "pandas",
        "numpy", "tensorflow", "sql", "statistics"
    ],
    "DevOps Engineer": [
        "aws", "docker", "kubernetes", "terraform",
        "jenkins", "linux", "ci/cd"
    ]
}

def lambda_handler(event, context):

    bucket = event['Records'][0]['s3']['bucket']['name']
    key = event['Records'][0]['s3']['object']['key']

    response = textract.detect_document_text(
        Document={
            'S3Object': {
                'Bucket': bucket,
                'Name': key
            }
        }
    )

    extracted_text = ""

    for block in response['Blocks']:
        if block['BlockType'] == 'LINE':
            extracted_text += block['Text'] + " "

    extracted_text_lower = extracted_text.lower()

    target_role = os.environ['TARGET_ROLE']

    required_keywords = TARGET_ROLE_KEYWORDS.get(target_role, [])

    matched_skills = []
    missing_skills = []

    for keyword in required_keywords:
        if keyword in extracted_text_lower:
            matched_skills.append(keyword)
        else:
            missing_skills.append(keyword)

    match_percentage = int(
        (len(matched_skills) / len(required_keywords)) * 100
    ) if required_keywords else 0

    entities = comprehend.detect_entities(
        Text=extracted_text[:5000],
        LanguageCode='en'
    )

    detected_entities = [e['Text'] for e in entities['Entities']]

    result = {
        'ResumeID': key,
        'JobRole': target_role,
        'MatchedSkills': matched_skills,
        'MissingSkills': missing_skills,
        'MatchPercentage': match_percentage,
        'DetectedEntities': detected_entities
    }

    table.put_item(Item=result)

    if os.environ.get('SNS_TOPIC_ARN'):
        sns.publish(
            TopicArn=os.environ['SNS_TOPIC_ARN'],
            Subject='Resume Analysis Result',
            Message=json.dumps(result, indent=2)
        )

    return {
        'statusCode': 200,
        'body': json.dumps(result)
    }