
import json
import boto3
import uuid
from datetime import datetime, timezone
from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError

dynamodb = boto3.resource("dynamodb")

mice_table = dynamodb.Table("MICE")
records_table = dynamodb.Table("DAILY_RECORDS")

ALLOWED_ORIGIN = "https://incredible-sprite-a9cba1.netlify.app"

def response(status, data):
    return {
        "statusCode": status,
        "headers": {
            "Content-Type": "application/json"
        },
        "body": json.dumps(data, default=str)
    }


def scan_all(table):
    """Fetch all items, including subsequent DynamoDB scan pages."""
    items = []
    scan_kwargs = {}

    while True:
        result = table.scan(**scan_kwargs)
        items.extend(result.get("Items", []))

        last_key = result.get("LastEvaluatedKey")
        if not last_key:
            break

        scan_kwargs["ExclusiveStartKey"] = last_key

    return items


def lambda_handler(event, context):
    try:
        method = event.get(
            "requestContext", {}
        ).get("http", {}).get(
            "method", event.get("httpMethod", "GET")
        )

        path = event.get("rawPath", event.get("path", "/")).rstrip("/") or "/"

        if method == "OPTIONS":
            return response(200, {"message": "CORS ready"})

        body = event.get("body") or "{}"

        if event.get("isBase64Encoded"):
            import base64
            body = base64.b64decode(body).decode("utf-8")

        data = json.loads(body) if isinstance(body, str) else body

        # 1. Register one mouse
        if method == "POST" and path == "/mice":

            mouse_id = str(data.get("mouse_id", "")).strip().upper()

            if not mouse_id:
                return response(400, {"error": "Mouse ID is required"})

            item = {
                "mouse_id": mouse_id,
                "name": data.get("name", ""),
                "experiment_id": data.get("experiment_id", ""),
                "protocol": data.get("protocol", ""),
                "status": data.get("status", "Active"),
                "created_at": datetime.now(timezone.utc).isoformat()
            }

            try:
                mice_table.put_item(
                    Item=item,
                    ConditionExpression="attribute_not_exists(mouse_id)"
                )
            except ClientError as error:
                if error.response["Error"]["Code"] == "ConditionalCheckFailedException":
                    return response(409, {"error": "Mouse ID already exists"})
                raise

            return response(201, {
                "message": "Mouse registered successfully",
                "mouse": item
            })

        # 2. List registered mice
        if method == "GET" and path == "/mice":

            mice = scan_all(mice_table)

            return response(200, {
                "mice": mice,
                "total": len(mice)
            })

        # 3. Bulk register mice from MICE Excel sheet
        if method == "POST" and path == "/mice/bulk":

            rows = data.get("mice", [])

            if not isinstance(rows, list) or len(rows) > 100:
                return response(400, {
                    "error": "Provide a list of at most 100 mice"
                })

            imported = 0
            skipped = 0
            errors = []

            for index, row in enumerate(rows, start=1):

                mid = str(row.get("mouse_id", "")).strip().upper()

                if not mid:
                    errors.append({
                        "row": index,
                        "error": "Mouse ID is required"
                    })
                    continue

                item = {
                    "mouse_id": mid,
                    "name": row.get("name", ""),
                    "experiment_id": row.get("experiment_id", ""),
                    "protocol": row.get("protocol", ""),
                    "status": row.get("status", "Active"),
                    "created_at": datetime.now(timezone.utc).isoformat()
                }

                try:
                    mice_table.put_item(
                        Item=item,
                        ConditionExpression="attribute_not_exists(mouse_id)"
                    )
                    imported += 1

                except ClientError as error:

                    if error.response["Error"]["Code"] == "ConditionalCheckFailedException":
                        skipped += 1
                    else:
                        errors.append({
                            "row": index,
                            "mouse_id": mid,
                            "error": str(error)
                        })

            return response(200, {
                "message": "Mouse bulk import completed",
                "imported": imported,
                "already_exists": skipped,
                "errors": errors
            })

        # 4. Add one daily research record
        if method == "POST" and path == "/records":

            mouse_id = str(data.get("mouse_id", "")).strip().upper()

            if not mouse_id or not data.get("date"):
                return response(400, {
                    "error": "Mouse ID and date are required"
                })

            mouse = mice_table.get_item(
                Key={"mouse_id": mouse_id}
            ).get("Item")

            if not mouse:
                return response(404, {"error": "Mouse not found"})

            record = {
                "mouse_id": mouse_id,
                "record_id": (
                    datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
                    + "-" + uuid.uuid4().hex[:8]
                ),
                "date": data["date"],
                "experiment_id": data.get("experiment_id", ""),
                "protocol": data.get("protocol", ""),
                "dose": data.get("dose", ""),
                "observation": data.get("observation", ""),
                "result": data.get("result", ""),
                "created_at": datetime.now(timezone.utc).isoformat()
            }

            records_table.put_item(Item=record)

            return response(201, {
                "message": "Research record saved",
                "record": record
            })

        # 5. Get all research records
        if method == "GET" and path == "/records":

            records = scan_all(records_table)

            records.sort(
                key=lambda x: str(x.get("created_at", "")),
                reverse=True
            )

            return response(200, {
                "records": records,
                "total": len(records)
            })

        # 6. Bulk research record import from DAILY_RECORDS sheet
        if method == "POST" and path == "/records/bulk":

            rows = data.get("records", [])

            if not isinstance(rows, list) or len(rows) > 100:
                return response(400, {
                    "error": "Provide a list of at most 100 records"
                })

            imported = 0
            errors = []

            with records_table.batch_writer() as batch:

                for index, row in enumerate(rows, start=1):

                    mid = str(row.get("mouse_id", "")).strip().upper()

                    if not mid or not row.get("date"):
                        errors.append({
                            "row": index,
                            "error": "Mouse ID and date are required"
                        })
                        continue

                    mouse = mice_table.get_item(
                        Key={"mouse_id": mid}
                    ).get("Item")

                    if not mouse:
                        errors.append({
                            "row": index,
                            "error": f"Mouse {mid} not found"
                        })
                        continue

                    record = {
                        "mouse_id": mid,
                        "record_id": (
                            datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
                            + "-" + uuid.uuid4().hex[:8]
                        ),
                        "date": str(row["date"]),
                        "experiment_id": row.get("experiment_id", ""),
                        "protocol": row.get("protocol", ""),
                        "dose": row.get("dose", ""),
                        "observation": row.get("observation", ""),
                        "result": row.get("result", ""),
                        "created_at": datetime.now(timezone.utc).isoformat()
                    }

                    batch.put_item(Item=record)
                    imported += 1

            return response(200, {
                "message": "Research record import completed",
                "imported": imported,
                "errors": errors
            })

        # 7. Dashboard statistics
        if method == "GET" and path == "/dashboard":

            mice = scan_all(mice_table)
            records = scan_all(records_table)

            active_mice = sum(
                1 for mouse in mice
                if str(mouse.get("status", "")).lower() == "active"
            )

            records.sort(
                key=lambda x: str(x.get("created_at", "")),
                reverse=True
            )

            mice.sort(
                key=lambda x: str(x.get("created_at", "")),
                reverse=True
            )

            return response(200, {
                "registered_mice": len(mice),
                "active_mice": active_mice,
                "records_loaded": len(records),
                "recent_mice": mice[:10],
                "recent_records": records[:10],
                "api_status": "Connected"
            })

        # 8. Get mouse profile and complete history
        if method == "GET" and path.startswith("/mice/"):

            mouse_id = path.split("/")[-1].strip().upper()

            mouse = mice_table.get_item(
                Key={"mouse_id": mouse_id}
            ).get("Item")

            if not mouse:
                return response(404, {"error": "Mouse not found"})

            result = records_table.query(
                KeyConditionExpression=Key("mouse_id").eq(mouse_id)
            )

            return response(200, {
                "mouse": mouse,
                "records": result.get("Items", [])
            })

        return response(404, {"error": "Route not found"})

    except Exception as error:
        print("LIMBS API error:", str(error))
        return response(500, {"error": str(error)})
