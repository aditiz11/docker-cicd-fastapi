
import boto3
from botocore.exceptions import ClientError

dynamodb = boto3.resource(
    "dynamodb",
    region_name="ap-south-1",
    endpoint_url="http://localhost:8001",
    aws_access_key_id="local",
    aws_secret_access_key="local"
)

table_name = "cloud-task-manager-tasks"

try:
    table = dynamodb.create_table(
        TableName=table_name,
        KeySchema=[
            {
                "AttributeName": "id",
                "KeyType": "HASH"
            }
        ],
        AttributeDefinitions=[
            {
                "AttributeName": "id",
                "AttributeType": "S"
            }
        ],
        BillingMode="PAY_PER_REQUEST"
    )

    table.wait_until_exists()
    print(f"Created DynamoDB table: {table_name}")

except ClientError as error:
    if error.response["Error"]["Code"] == "ResourceInUseException":
        print(f"Table already exists: {table_name}")
    else:
        raise
