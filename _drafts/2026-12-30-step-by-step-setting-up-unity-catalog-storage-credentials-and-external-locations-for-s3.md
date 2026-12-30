---
title: "Step-by-Step: Setting Up Unity Catalog Storage Credentials and External Locations for S3"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Learn how to securely connect Databricks Unity Catalog to AWS S3 using IAM roles, storage credentials, and external locations to query cloud data without managing static keys."
categories:
  - "Databricks"
  - "Unity Catalog"
  - "AWS S3"
  - "Data Engineering"
  - "Cloud Security"
tags:
  - "databricks"
  - "unity catalog"
  - "aws s3"
  - "data engineering"
  - "cloud security"
source_url: "https://www.youtube.com/watch?v=khM_7vkk8A4"
video_id: "khM_7vkk8A4"
channel: "Databricks"
---

# Step-by-Step: Setting Up Unity Catalog Storage Credentials and External Locations for S3

Hardcoding AWS access keys and secrets directly inside data engineering notebooks is an easy trap to fall into, but it introduces serious security risks. If someone copies a notebook or shares code across teams, those cloud credentials can easily leak.

Databricks Unity Catalog solves this problem by separating access control from raw cloud storage. Instead of individual users managing credentials, platform admins configure two core building blocks:

1. **Storage Credentials**: An object in Unity Catalog representing an authentication mechanism, specifically an AWS IAM role.
2. **External Locations**: A securable object linking that Storage Credential to a specific cloud path (such as `s3://your-bucket-name`).

Here is a practical walkthrough on configuring both in AWS and Databricks so your team can query S3 files securely and govern them as native tables.

---

## 1. Configure the AWS IAM Role and Trust Relationship

Before touching the Databricks UI, you need an AWS IAM role that Unity Catalog can assume to interact with your S3 bucket.

### Make the Role Self-Assuming with an External ID

Under the **Trust relationships** tab of your IAM role, the trust policy must explicitly allow the role to assume itself. This self-assuming pattern ensures that Unity Catalog's execution context can assume the role on your behalf.

In addition, you need to enforce an `sts:ExternalId` condition. This external ID acts like a shared secret between your Databricks workspace and AWS, preventing cross-tenant impersonation:

![AWS IAM trust policy JSON definition showing self-assuming role and external ID](/assets/images/2026-12-30-step-by-step-setting-up-unity-catalog-storage-credentials-and-external-locations-for-s3/shot_01_00-00-25.jpg)

Make sure the `Principal` block points to the role's own ARN and matches the external ID Databricks provides during setup.

### Set S3 Permissions on the Bucket and Contents

Next, attach an IAM policy to grant read and write access to your target S3 bucket. A common stumbling block is granting permissions only to the bucket root or only to the objects. You need both:

- `arn:aws:s3:::your-bucket-name` (allows listing bucket contents)
- `arn:aws:s3:::your-bucket-name/*` (allows reading and writing individual objects)

![AWS IAM S3 permissions policy listing bucket resource ARNs](/assets/images/2026-12-30-step-by-step-setting-up-unity-catalog-storage-credentials-and-external-locations-for-s3/shot_02_00-00-50.jpg)

Once your IAM role and policies are saved, copy the role's ARN.

---

## 2. Create and Validate the Storage Credential in Databricks

With AWS configured, switch over to your Databricks workspace.

1. Open **Catalog Explorer** and navigate to **External Data > Credentials**.
2. Click **Create credential**.
3. Select AWS IAM Role, name your credential, and paste the IAM Role ARN from AWS.

![Databricks Storage Credential creation screen and validation results](/assets/images/2026-12-30-step-by-step-setting-up-unity-catalog-storage-credentials-and-external-locations-for-s3/shot_03_00-01-15.jpg)

When you save, Databricks generates an **External ID**. If you haven't already updated your AWS trust policy with this value, copy it into line 15 of your IAM trust policy JSON now.

Click **Validate configuration** in the right-hand panel. Databricks will test whether it can successfully assume the IAM role using the external ID. Ensure all tests pass before continuing.

---

## 3. Register the S3 External Location

Now that Databricks has a verified identity to access AWS, you can map that identity to a specific storage path.

1. In Catalog Explorer, click **External Data > External Locations**.
2. Click **Create location**.
3. Enter a descriptive name for the location.
4. Set the **Storage type** to `S3`.
5. Enter the S3 bucket URI (for example, `s3://databricks-demo-ingestion`).
6. Select the storage credential you just created from the dropdown.

![External Location setup form linking S3 URL to the storage credential](/assets/images/2026-12-30-step-by-step-setting-up-unity-catalog-storage-credentials-and-external-locations-for-s3/shot_04_00-01-55.jpg)

Click **Create**, then run the connection test. Unity Catalog verifies that it can list and access the root of the specified S3 path.

---

## 4. Browse Files and Register a Governed Table

With the external location validated, users no longer need to write raw S3 connection strings or mount storage manually. You can explore the bucket's contents directly inside Databricks.

Click over to the **Browse** tab within the external location details. You will see the directory tree and raw files stored in your S3 bucket:

![File browser previewing the CSV file inside the S3 external location](/assets/images/2026-12-30-step-by-step-setting-up-unity-catalog-storage-credentials-and-external-locations-for-s3/shot_05_00-02-22.jpg)

To register raw files as a queryable Unity Catalog table:

1. Select the file (for example, a CSV file) and click **Create table**.
2. Choose your target **Catalog** and **Schema** (such as `demo_workspace.default`).
3. Name your table (for example, `parks`).
4. Preview the schema and parsed sample data.

![Completed Unity Catalog table view showing the generated schema and data](/assets/images/2026-12-30-step-by-step-setting-up-unity-catalog-storage-credentials-and-external-locations-for-s3/shot_06_00-02-50.jpg)

Hit **Create table**. In a few seconds, Databricks registers the data in Unity Catalog. Analysts and engineers can now query this table using standard SQL, apply column-level access controls, and track data lineage—all backed directly by your raw S3 storage.

---

## Key Takeaways

- **Decoupled Security**: Storage Credentials handle AWS authentication, while External Locations govern access to specific S3 bucket paths.
- **Self-Assuming IAM Roles**: Your AWS role's trust policy must include its own ARN and the specific External ID generated by Databricks.
- **Two-Part Resource ARNs**: Remember to include both the bucket ARN (`arn:aws:s3:::bucket`) and the object wildcard ARN (`arn:aws:s3:::bucket/*`) in your IAM permissions policy.
- **Built-in UI Validation**: Always use the test connection tools in Databricks after creating credentials and external locations to catch permission mismatches immediately.

---

*Based on the technical walkthrough from the [Databricks YouTube Channel](https://www.youtube.com/watch?v=khM_7vkk8A4).*
