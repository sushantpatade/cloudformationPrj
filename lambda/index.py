import json
import os
import urllib.parse
import boto3

s3 = boto3.client("s3")


def lambda_handler(event, context):
    output_bucket = os.environ["OUTPUT_BUCKET"]
    processed_files = []
    print(f'New run-- {event.get("Records")}')
    for record in event.get("Records", []):
        source_bucket = record["s3"]["bucket"]["name"]
        file_key = urllib.parse.unquote_plus(record["s3"]["object"]["key"])

        print(f"Reading file '{file_key}' from bucket '{source_bucket}'")

        # 1. Read the uploaded file from the Input S3 bucket
        response = s3.get_object(Bucket=source_bucket, Key=file_key)
        content = response["Body"].read().decode("utf-8")

        # 2. Process the content (example: convert text to uppercase)
        processed_content = content.upper()
        output_key = f"processed-{file_key}"

        # 3. Write the result into the Output S3 bucket
        s3.put_object(
            Bucket=output_bucket,
            Key=output_key,
            Body=processed_content.encode("utf-8"),
            ContentType="text/plain",
        )

        print(f"Saved processed file to 's3://{output_bucket}/{output_key}'")
        processed_files.append(output_key)

    return {
        "statusCode": 200,
        "body": json.dumps({
            "message": "Files processed successfully",
            "processed_files": processed_files,
        }),
    }
