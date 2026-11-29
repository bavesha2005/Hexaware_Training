// Run with: mongosh "mongodb://localhost:27017/?replicaSet=rs0" watch_alerts.js
// Prints every newly inserted fraud alert.

const database = db.getSiblingDB("banking");
const alerts = database.getCollection("fraud_alerts");

const stream = alerts.watch([
  { $match: { operationType: "insert" } }
]);

print("Watching inserts in banking.fraud_alerts. Press Ctrl+C to stop.");

try {
  while (stream.hasNext()) {
    const change = stream.next();
    printjson({
      alert: change.fullDocument,
      receivedAt: new Date()
    });
  }
} finally {
  stream.close();
}
