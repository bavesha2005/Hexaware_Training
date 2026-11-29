# Set 1 – Retail Price Change Audit

A SQL Server and MongoDB implementation of a retail price auditing system that records price changes and prevents products from being sold below their cost price.

## 📁 Project Files

| File | Description |
|---|---|
| `solution.sql` | Table creation, sample data, triggers, and single-row/multi-row test cases. |
| `watch_changes.js` | MongoDB Change Stream watcher for monitoring product price updates. |
| `README.md` | Project documentation and execution instructions. |

## 🛠️ Requirements

- SQL Server 2025 or a compatible recent version
- SQL Server Management Studio (SSMS)
- MongoDB configured as a replica set or sharded cluster
- MongoDB Shell (`mongosh`)

## SQL Server – Execution

1. Open `solution.sql` in SQL Server Management Studio.
2. Select a dedicated practice database.
3. Execute the entire SQL file.
4. Review the result sets and execution messages.

The SQL file includes:
- Table creation and sample data.
- `AFTER UPDATE` audit trigger.
- `INSTEAD OF UPDATE` price validation trigger.
- Single-row and multi-row update tests.

## MongoDB – Execution

### 1. Start the Change Stream Watcher

Run the following command in your terminal:

```bash
mongosh "mongodb://localhost:27017/?replicaSet=rs0" watch_changes.js
```

### 2. Generate a Price Change Event

Open another MongoDB Shell session and execute:

```javascript
use retail

db.products.insertOne({
    _id: 1,
    name: "Keyboard",
    price: 750
})

db.products.updateOne(
    { _id: 1 },
    { $set: { price: 800 } }
)
```

The watcher should detect the update and print the corresponding change event.

---

**Technologies:** SQL Server | T-SQL | MongoDB | JavaScript | Change Streams
