import io, zipfile, sys, json, time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from pipeline import BUCKET, COURSE, ESCO, DB, ROOT
NAME = "skillgraph-pilot-v4"
OLD = "skillgraph-daily-pipeline"
#Python SDK for AWS-boto3->lets python perform aws operations programmaticaly
def main(cmd):
    import boto3
    client = lambda n: boto3.client(n, region_name="us-east-1")
    s3, lam, sfn, sch = map(client, ["s3", "lambda", "stepfunctions", "scheduler"])
    if cmd == "check":#internal function to check all the resources
        def check(name, fn):
            try:
                print(name, fn())
            except Exception as e:#if fail or not correct it continue remaining checks
                print(
                    name,
                    getattr(e, "response", {})
                    .get("Error", {})
                    .get("Code", type(e).__name__),
                )
        def schedule():
            x = sch.get_schedule(Name=OLD)
            t = x["Target"]
            return [
                x["State"],
                x["ScheduleExpression"],
                x.get("ScheduleExpressionTimezone"),
                "workflow_target",
                t["Arn"].endswith(":stateMachine:skillgraph-workflow"),
                "live_input",
                json.loads(t.get("Input") or "{}")
                .get("ingestion_event", {})
                .get("mode")
                == "live",
            ]
        check("Original schedule", schedule)
        for key in [COURSE, ESCO]:
            check(key, lambda: s3.head_object(Bucket=BUCKET, Key=key)["ContentLength"])
        check(
            "Database", lambda: client("glue").get_database(Name=DB)["Database"]["Name"]
        )
        check(
            "Athena",
            lambda: client("athena").get_work_group(WorkGroup="primary")["WorkGroup"][
                "State"
            ],
        )
        check(
            "Workflow",
            lambda: [
                x["status"]
                for p in sfn.get_paginator("list_state_machines").paginate()
                for m in p["stateMachines"]
                if m["name"] == "skillgraph-workflow"
                for x in sfn.list_executions(
                    stateMachineArn=m["stateMachineArn"], maxResults=5
                )["executions"]
            ],
        )
        check(
            "LabRole",
            lambda: client("iam").get_role(RoleName="LabRole")["Role"]["RoleName"],
        )
        return
    if cmd == "results": #function to get json content in chronological order
        reports = []
        for page in s3.get_paginator("list_objects_v2").paginate( #allows the code to retrieve multiple pages of results
            Bucket=BUCKET, Prefix=ROOT + "runs/"
        ):
            for obj in page.get("Contents", []):
                if obj["Key"].endswith(("success.json", "failure.json", "start.json")):
                    r = json.load(s3.get_object(Bucket=BUCKET, Key=obj["Key"])["Body"])
                    reports.append((r["start"], obj["Key"].split("/")[-1], r))
        for _, state, r in sorted(reports):
            print(
                state,
                {
                    k: r[k]
                    for k in [
                        "start",
                        "trigger",
                        "scheduled_time",
                        "delivery",
                        "candidates",
                        "detected",
                        "links",
                        "error",
                        "scanned_bytes",
                        "public_pdfs",
                        "private_documents",
                        "source_status",
                        "approved_added",
                        "release",
                        "dashboard_key",
                        "eurojobs_status",
                        "eurojobs_candidates",
                        "eurojobs_early_career",
                    ]
                    if k in r
                },
            )
            if "scenarios" in r:
                print(r["scenarios"][-2])
        return
    account = client("sts").get_caller_identity()["Account"] #aws account being used
    arn = "arn:aws:states:us-east-1:" + account + ":stateMachine:" + NAME #amazon resource name and allows services to refrence one anohther
    role = "arn:aws:iam::" + account + ":role/LabRole"#iam role
    if cmd in ("install", "upgrade"):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:#in-memory file->zip archive
            for n in [
                "engine.py",
                "pipeline.py",
                "decision.py",
                "sources.py",
                "public_urls.json",
                "analytics.py",
                "source_registry.json",
                "segments.py",
                "reporting.py",
                "eurojobs.py",
            ]:
                z.write(Path(__file__).with_name(n), n)
            for fpath in Path(__file__).with_name("pypdf").rglob("*"):
                if fpath.is_file() and "__pycache__" not in fpath.parts:
                    z.write(
                        fpath,
                        "pypdf/"
                        + str(fpath.relative_to(Path(__file__).with_name("pypdf"))),
                    )
        if cmd == "upgrade":#updates the existing Lambda function without creating an entirely new one
            f = lam.update_function_code(FunctionName=NAME, ZipFile=buf.getvalue())
            lam.get_waiter("function_updated_v2").wait(FunctionName=NAME)
            print(
                "Updated existing pilot code. Prior executions and S3 results preserved."
            )
            return
        f = lam.create_function( #creating lambda
            FunctionName=NAME,
            Runtime="python3.12",
            Role=role,
            Handler="pipeline.handler",
            Code={"ZipFile": buf.getvalue()},
            Timeout=600,
            MemorySize=1024,
        )
        lam.get_waiter("function_active_v2").wait(FunctionName=NAME)
        definition = { #creating step function
            "StartAt": "RunPilot",
            "States": {
                "RunPilot": { #one task
                    "Type": "Task",
                    "Resource": f["FunctionArn"],
                    "TimeoutSeconds": 615,
                    "End": True,
                }
            },
        }
        sfn.create_state_machine(
            name=NAME, roleArn=role, definition=json.dumps(definition), type="STANDARD"
        )
        print("Created separate pilot resources. No schedule started.")
    elif cmd in ("manual", "failure"):
        print(
            sfn.start_execution(
                stateMachineArn=arn,
                input=json.dumps(
                    {"trigger": "manual", "test_failure": cmd == "failure"} #true or false
                ),
            )["startDate"]
        ) #allows to test the normal pipeline and intentionally test failure handling
    elif cmd in ("two-tests", "one-test", "daily"):
        sfn.describe_state_machine(stateMachineArn=arn)
        now = datetime.now(timezone.utc)
        for m in ([3, 16] if cmd == "two-tests" else [3] if cmd == "one-test" else [0]):
            expr = (
                "at(" + (now + timedelta(minutes=m)).strftime("%Y-%m-%dT%H:%M:%S") + ")"
                if m
                else "cron(0 9 * * ? *)"
            )
            name = NAME + (
                "-upgrade-test"
                if cmd == "one-test"
                else "-test-" + str(m) if m else "-daily"
            )
            payload = dict(
                trigger=name,
                scheduled_time="<aws.scheduler.scheduled-time>",
                delivery="<aws.scheduler.execution-id>",
            )
            sch.create_schedule(
                Name=name,
                ScheduleExpression=expr,
                ScheduleExpressionTimezone="UTC" if m else "Europe/Berlin",
                FlexibleTimeWindow={"Mode": "OFF"},
                ActionAfterCompletion="DELETE" if m else "NONE",
                Target={
                    "Arn": arn,
                    "RoleArn": role,
                    "Input": json.dumps(payload),
                    "RetryPolicy": {
                        "MaximumRetryAttempts": 1,
                        "MaximumEventAgeInSeconds": 120,
                    },
                },
            )
            print(name, expr)
    elif cmd == "multisource": #retrieves the latest successful multi-source report
        reports = []
        for page in s3.get_paginator("list_objects_v2").paginate(
            Bucket=BUCKET, Prefix=ROOT + "runs/"
        ):
            for obj in page.get("Contents", []):
                if obj["Key"].endswith("/success.json"):
                    r = json.load(s3.get_object(Bucket=BUCKET, Key=obj["Key"])["Body"])
                    if "eurojobs" in r:
                        reports.append(r)
        if not reports:
            raise SystemExit("No multisource report yet")
        r = max(reports, key=lambda x: x["start"])
        x = r["eurojobs"]
        print(
            "EUROJOBS:",
            {
                k: x[k]
                for k in (
                    "status",
                    "searches",
                    "quality",
                    "country_counts",
                    "seniority_counts",
                    "explicit_early_career_count",
                    "eu_country_count",
                    "possible_cross_source_overlaps",
                    "athena_verified",
                    "scanned_bytes",
                    "errors",
                )
                if k in x
            },
        )
        if "analytics" in x:
            print("TOP CROSS-SOURCE COMPARISONS:", x["comparison"][:12])
            print("WORKSHOP PORTFOLIO:", x["analytics"]["workshop_scenarios"][-2])
            print(
                "EARLY CAREER PORTFOLIO:", x["early_career"]["workshop_scenarios"][-2]
            )
            print("EU PORTFOLIO:", x["eu_subset"]["workshop_scenarios"][-2])
    elif cmd == "evidence":
        history = []
        for page in s3.get_paginator("list_objects_v2").paginate(
            Bucket=BUCKET, Prefix=ROOT + "runs/"
        ):
            for obj in page.get("Contents", []):
                if obj["Key"].endswith(("success.json", "failure.json")):
                    r = json.load(s3.get_object(Bucket=BUCKET, Key=obj["Key"])["Body"])
                    fields = [
                        "start",
                        "finished",
                        "trigger",
                        "scheduled_time",
                        "delivery",
                        "input_rows",
                        "unique",
                        "duplicates",
                        "rejected",
                        "candidates",
                        "detected",
                        "links",
                        "scanned_bytes",
                        "source_status",
                        "public_pdfs",
                        "private_documents",
                        "release",
                        "error",
                        "eurojobs_status",
                        "eurojobs_candidates",
                        "eurojobs_early_career",
                        "total_analytics_bytes",
                    ]
                    row = {key: r.get(key) for key in fields}
                    row["outcome"] = (
                        "SUCCEEDED"
                        if obj["Key"].endswith("/success.json")
                        else "FAILED"
                    )
                    history.append(row)
        executions = []
        for page in sfn.get_paginator("list_executions").paginate(stateMachineArn=arn):
            for x in page["executions"]:
                executions.append(
                    dict(
                        status=x["status"],
                        start=x["startDate"].isoformat(),
                        end=x["stopDate"].isoformat() if x.get("stopDate") else None,
                    )
                )
        Path("SkillGraph_Run_Evidence.json").write_text(
            json.dumps(
                dict(
                    runs=sorted(history, key=lambda r: r["start"]),
                    executions=executions,
                ),
                indent=2,
            )
        )
        print("Saved SkillGraph_Run_Evidence.json")#execution evidence (Run reports from S3+Execution statuses from Step Functions)
    elif cmd == "monitor":#
        cw = client("cloudwatch")
        for metric in ("ExecutionsFailed", "ExecutionsTimedOut"):#creates 2 alarms monitoring failed and timed-out executions
            cw.put_metric_alarm(
                AlarmName=NAME + "-" + metric,
                AlarmDescription="SkillGraph workflow health; view alarm state in CloudWatch.",
                Namespace="AWS/States",
                MetricName=metric,
                Dimensions=[{"Name": "StateMachineArn", "Value": arn}],
                Statistic="Sum",
                Period=300,
                EvaluationPeriods=1,
                Threshold=1,
                ComparisonOperator="GreaterThanOrEqualToThreshold",
                TreatMissingData="notBreaching",
            )
            print("Alarm configured:", NAME + "-" + metric)
    elif cmd == "dashboard": #downloads the latest successful HTML dashboard and JSON report to CloudShell
        reports = []
        for page in s3.get_paginator("list_objects_v2").paginate(
            Bucket=BUCKET, Prefix=ROOT + "runs/"
        ):
            for obj in page.get("Contents", []):
                if obj["Key"].endswith("/success.json"):
                    r = json.load(s3.get_object(Bucket=BUCKET, Key=obj["Key"])["Body"])
                    if "dashboard_key" in r:
                        reports.append(r)
        if not reports:
            raise SystemExit("No successful dashboard run yet")
        r = max(reports, key=lambda x: x["start"])
        s3.download_file(BUCKET, r["dashboard_key"], "SkillGraph_Dashboard.html")
        Path("SkillGraph_Latest_Report.json").write_text(json.dumps(r, indent=2))
        print("Saved SkillGraph_Dashboard.html and SkillGraph_Latest_Report.json")
    elif cmd == "stop-daily":
        sch.delete_schedule(Name=NAME + "-daily")
    else:
        raise SystemExit("Unknown command")
if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "check")
