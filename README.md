# Website Uptime Monitor

A serverless monitor on AWS that checks a website every 5 minutes, records each result and emails me when the site goes down or comes back up.

## How it works

```mermaid
flowchart LR
    E[EventBridge<br>every 5 minutes] --> L[Lambda<br>Python]
    L -->|HTTP request| W[Website]
    L <-->|read last, save new| D[(DynamoDB)]
    L -->|only on change| S[SNS]
    S --> M[Email]
```

1. EventBridge runs the Lambda function on a schedule.
2. The function requests the site. Only HTTP 200 counts as up.
3. It compares the result with the last one stored in DynamoDB.
4. If the state changed, it publishes an alert to SNS.
5. It saves the time, status and response time.

## Design decisions

- **Serverless:** no server to manage, and code runs only when needed.
- **Alerts on change only:** one outage does not send an email every 5 minutes.
- **Least privilege:** the added permissions are limited to `PutItem` and `Query` on one table and `Publish` on one topic.
- **Configuration:** `TARGET_URL`, `TABLE_NAME` and `TOPIC_ARN` can be set as environment variables.

## Testing

I pointed `TARGET_URL` at a missing page. The function recorded a 404 and I received the "Website is DOWN" email.

## Limitations and next steps

- One failed check triggers an alert. Requiring two in a row would reduce false alarms.
- The AWS resources were created in the console. Next: define them in Terraform.
- Deployment is manual. Next: deploy from GitHub Actions using OIDC.
- There are no automated tests in the repository yet.
