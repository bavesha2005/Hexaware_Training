# Day 10 – Triggers and Change Detection

This repository contains solutions for all three assignment sets covering **SQL Server Triggers and MongoDB Change Streams**.

Each set contains exactly **TWO code files**:

1. `solution.sql` – Contains all SQL Server table setup, trigger definitions, sample data, and test/evidence queries in a single file.
2. MongoDB JavaScript file – Contains the change-stream watcher for the respective set.

Each set also includes a `README.md` with setup instructions, execution steps, design decisions, and assignment explanations.

The `execution_output.txt` files describe expected observations. They are illustrative outputs, not actual database execution logs.

## 📁 Project Structure

```text
Day 10/
│
├── README.md
│
├── Set 1 - Retail Price Change Audit/
│   ├── README.md
│   ├── solution.sql
│   └── watch_changes.js
│
├── Set 2 - Bank Account Balance Guard/
│   ├── README.md
│   ├── solution.sql
│   └── watch_alerts.js
│
└── Set 3 - Hospital Bed Capacity Control/
    ├── README.md
    ├── solution.sql
    └── watch_wards.js
```

## 🛠️ Requirements

### SQL Server
- SQL Server 2025 or a recent compatible version.
- SQL Server Management Studio (SSMS).

### MongoDB
- MongoDB running as a replica set or sharded cluster.
- MongoDB Shell (`mongosh`) for executing change-stream scripts.

## 🚀 Running the Assignments

Follow these steps for each assignment set.

### 1. Execute the SQL Solution

1. Open the respective `solution.sql` file in SQL Server Management Studio.
2. Select a dedicated practice database.
3. Execute the **entire SQL file**.
4. Review the result grids and execution messages.
5. Compare the results with the corresponding `execution_output.txt` file.

All SQL setup, trigger definitions, and test queries are consolidated into a single SQL file per set.

### 2. Start the MongoDB Change Stream Watcher

Open a terminal and execute the corresponding MongoDB JavaScript file.

Example:

```bash
mongosh "mongodb://localhost:27017/?replicaSet=rs0" watch_changes.js
```

Use the appropriate watcher for each set:

| Assignment | MongoDB File |
|---|---|
| Set 1 – Retail Price Change Audit | `watch_changes.js` |
| Set 2 – Bank Account Balance Guard | `watch_alerts.js` |
| Set 3 – Hospital Bed Capacity Control | `watch_wards.js` |

### 3. Generate MongoDB Events

Open another MongoDB Shell session and insert or update the sample documents provided in the respective set's `README.md`.

The running change-stream watcher should detect the relevant database events and display the corresponding information.

## 💻 Technologies Used

- **Database:** Microsoft SQL Server
- **Query Language:** T-SQL
- **NoSQL Database:** MongoDB
- **Programming Language:** JavaScript
- **Database Features:** SQL Triggers and MongoDB Change Streams
