# Set 2 – Bank Account Balance Guard

A SQL Server and MongoDB implementation of a banking audit system that tracks account transaction changes and prevents savings account balances from becoming negative.

## 📁 Project Files

| File | Description |
|---|---|
| `solution.sql` | Table and view creation, sample data, triggers, and test cases, including the five-account batch test. |
| `watch_alerts.js` | MongoDB Change Stream watcher for monitoring new fraud alerts. |
| `README.md` | Project documentation and execution instructions. |

## 🛠️ Requirements

- SQL Server 2025 or a compatible recent version
- SQL Server Management Studio (SSMS)
- MongoDB configured as a replica set or sharded cluster
- MongoDB Shell (`mongosh`)

## SQL Server – Execution

1. Open `solution.sql` in SQL Server Management Studio.
2. Select a dedicated practice database.
3. Execute the entire SQL file once.
4. Review the result sets and execution messages.

The SQL file includes:

- Table and view creation with sample data.
- `AFTER INSERT`, `UPDATE`, and `DELETE` audit trigger.
- `INSTEAD OF UPDATE` trigger to prevent negative savings balances.
- Five-account batch update test.
- Nested and recursive trigger demonstrations.

## MongoDB – Execution

### 1. Start the Change Stream Watcher

Run the following command in your terminal:

```bash
mongosh "mongodb://localhost:27017/?replicaSet=rs0" watch_alerts.js
```

### 2. Generate a Fraud Alert Event

Open another MongoDB Shell session and execute:

```javascript
use banking

db.fraud_alerts.insertOne({
    accountId: 3,
    risk: "high",
    reason: "Unusual transfer"
})
```

The watcher should detect the newly inserted fraud alert and print the corresponding alert details.

---

**Technologies:** SQL Server | T-SQL | Triggers | MongoDB | JavaScript | Change Streams
