# Set 3 – Hospital Bed Capacity Control

A SQL Server and MongoDB implementation of a hospital bed capacity management system that prevents admissions beyond ward capacity and maintains an audit history of admission changes.

## 📁 Project Files

| File | Description |
|---|---|
| `solution.sql` | Table creation, sample data, capacity-control trigger, admission audit trigger, and test cases. |
| `watch_wards.js` | MongoDB Change Stream watcher for monitoring critical alerts in the `ward_alerts` collection. |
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

- Table creation and sample data.
- Trigger to prevent admissions when ward capacity is exceeded.
- `AFTER INSERT`, `UPDATE`, and `DELETE` admission audit trigger.
- Single-row and multi-row admission tests.
- Over-capacity test to demonstrate how SQL Server handles rejected admissions.

## MongoDB – Execution

### 1. Start the Change Stream Watcher

Run the following command in your terminal:

```bash
mongosh "mongodb://localhost:27017/?replicaSet=rs0" watch_wards.js
```

### 2. Generate a Critical Ward Alert

Open another MongoDB Shell session and execute:

```javascript
use hospital

db.ward_alerts.insertOne({
    ward: "ICU",
    severity: "critical",
    time: new Date(),
    message: "Capacity warning"
})
```

The watcher should detect the newly inserted critical alert and print the ward name and timestamp.

---

**Technologies:** SQL Server | T-SQL | Triggers | MongoDB | JavaScript | Change Streams
