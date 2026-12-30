---
title: "How to Connect Databricks Unity Catalog to AWS S3 Using Storage Credentials"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "A practical walkthrough on setting up Unity Catalog storage credentials and external locations to securely access and ingest data from AWS S3."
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
source_url: "https://www.youtube.com/watch?v=oysb7Kef0Bk"
video_id: "oysb7Kef0Bk"
channel: "Databricks"
---

# Connecting Databricks Unity Catalog to AWS S3: A Practical Walkthrough

Passing around long-lived AWS access keys to query raw data in cloud storage creates significant security risks. If an access key leaks or privileges are misconfigured, your entire data lake could be exposed.

Databricks Unity Catalog solves this by separating **who you authenticate as** from **where you are allowed to read or write**. Instead of giving engineers direct cloud keys or broad AWS permissions, Unity Catalog introduces two building blocks: **Storage Credentials** and **External Locations**.

Here is how these components work together, how to configure the necessary IAM role in AWS, and how to query an S3 bucket from Databricks.

---

## Storage Credentials vs. External Locations

Before touching any settings, it helps to understand how Unity Catalog structures storage access:

1. **Storage Credential**: Represents an authentication identity. In AWS, this is an IAM role ARN. In Azure, it would be an Azure Managed Identity. It defines how Databricks proves its identity to your cloud provider.
2. **External Location**: Combines that storage credential with a specific cloud storage path (for example, `s3://databricks-demo-ingestion`).

Think of a storage credential as a master keycard to your building, and an external location as permission to enter a specific room on the third floor. 

As a best practice, administrators should rarely grant users direct access to the storage credential itself. Instead, users and groups should receive read or write permissions only on the external location.

---

## Step 1: Configure the AWS IAM Role and Policies

To allow Unity Catalog to assume an IAM role, you need to set up two things in the AWS Management Console: a **trust relationship policy** and an **IAM permissions policy**.

### 1. The Trust Policy (Self-Assuming Role)

Databricks uses a self-assuming IAM role pattern paired with an external ID for secure access handshakes.

In your IAM role's **Trust relationships** tab, configure the JSON policy so that:
- The `Principal` block trusts both Databricks and the role's own ARN (making it self-assuming).
- The `Condition` block checks the `sts:ExternalId` matching the external ID provided by your Databricks workspace.

![AWS IAM Role Trust Relationship Policy](/assets/images/2026-12-30-how-to-connect-databricks-unity-catalog-to-aws-s3-using-storage-credentials/shot_01_00-02-00.jpg)

### 2. The Permissions Policy (S3 Bucket & Object Access)

Next, attach an IAM policy that allows Databricks to read and write to your specific S3 bucket.

A common pitfall here is granting access only to the bucket root or only to the files. Unity Catalog needs permissions on both:
- `arn:aws:s3:::<your-bucket-name>` (the bucket itself, needed for bucket-level checks)
- `arn:aws:s3:::<your-bucket-name>/*` (all objects inside the bucket)

![AWS IAM Policy S3 Resource Permissions](/assets/images/2026-12-30-how-to-connect-databricks-unity-catalog-to-aws-s3-using-storage-credentials/shot_02_00-02-38.jpg)

Once configured, copy the **Role ARN** from the role overview screen. You will need it in Databricks.

---

## Step 2: Register and Validate the Storage Credential

Now switch over to your Databricks workspace:

1. In the left navigation, open **Catalog** (Catalog Explorer).
2. Go to **External Data** and select **Credentials**.
3. Click **Create credential**.
4. Enter a name (such as `databricks_ingestion_credential`) and paste the **IAM Role ARN** you copied from AWS.
5. Click **Create**.

If you had not set up the external ID in AWS prior to this step, Databricks displays your unique external ID in the confirmation dialog. You can copy it back into your IAM trust policy.

Once created, click **Validate configuration** in the right-hand panel. Databricks will run automated checks against your AWS role.

![Creating and Validating Storage Credential in Databricks](/assets/images/2026-12-30-how-to-connect-databricks-unity-catalog-to-aws-s3-using-storage-credentials/shot_03_00-03-42.jpg)

Seeing green checkmarks confirms that Unity Catalog can assume the role and authenticate cleanly.

---

## Step 3: Create an External Location

With the credential verified, you can point Databricks to your target S3 bucket:

1. Under **External Data**, select **External Locations**.
2. Click **Create external location** and select the manual setup option.
3. Provide a name (for example, `databricks_ingestion_el`).
4. Set the **Storage type** to **S3**.
5. In the **URL** field, provide the bucket path: `s3://databricks-demo-ingestion`.
6. Select the storage credential you created in Step 2 from the dropdown.

![Creating External Location with S3 Bucket URL](/assets/images/2026-12-30-how-to-connect-databricks-unity-catalog-to-aws-s3-using-storage-credentials/shot_04_00-04-15.jpg)

Click **Create**, then click **Test connection**. If permissions are set correctly on both the bucket and wildcard paths in AWS, all tests will pass.

---

## Step 4: Browse S3 and Ingest Data into a Unity Catalog Table

Once the external location is established, you can inspect files in S3 without writing custom mounting scripts or leaving the Databricks UI.

Navigate to the **Browse** tab within your external location. You can view the files residing directly inside your S3 bucket.

![Browsing Files Within the External Location](/assets/images/2026-12-30-how-to-connect-databricks-unity-catalog-to-aws-s3-using-storage-credentials/shot_05_00-04-55.jpg)

From here, turning a raw file into a managed table takes just a few clicks:

1. Click **Create table** next to your source file (for example, a CSV file).
2. Select your destination **Catalog** and **Schema** (such as `default`).
3. Set your table name (for example, `parks`).
4. Review the data preview and schema inference generated by Databricks.

![Creating and Previewing Unity Catalog Table](/assets/images/2026-12-30-how-to-connect-databricks-unity-catalog-to-aws-s3-using-storage-credentials/shot_06_00-05-25.jpg)

Click **Create table**. Unity Catalog loads the data and creates a governed Delta table. 

You can now navigate to the table in Catalog Explorer, preview sample data, inspect column types, manage user permissions, and run SQL queries immediately.

---

## Key Takeaways

- **Decouple identity from path**: Storage credentials manage authentication via cloud IAM roles, while external locations pair those credentials with specific storage buckets and directories.
- **Configure self-assuming roles**: Databricks requires AWS IAM roles to include their own ARN in the trust policy and validate against a workspace-provided external ID.
- **Cover both bucket and object ARNs**: Always grant IAM permissions to both `arn:aws:s3:::bucket` and `arn:aws:s3:::bucket/*`.
- **Always validate**: Use the built-in configuration and connection testing tools in Databricks right after creating credentials and external locations to verify setup before users run queries.
- **Unified UI browsing**: Once registered, authorized users can browse cloud files and convert raw files into Unity Catalog tables directly from the workspace UI.

---

*Reference: This guide is based on the walkthrough presented by Shreel Shah, Scale Solutions Engineer at Databricks, in the tutorial [Setting up Unity Catalog Storage Credentials and External Locations for AWS S3](https://www.youtube.com/watch?v=oysb7Kef0Bk).*
