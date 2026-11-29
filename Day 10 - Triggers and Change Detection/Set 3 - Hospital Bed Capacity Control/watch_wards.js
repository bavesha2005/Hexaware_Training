// Run with: mongosh "mongodb://localhost:27017/?replicaSet=rs0" watch_wards.js
// Watches new critical alerts in hospital.ward_alerts.

const database = db.getSiblingDB("hospital");
const alerts = database.getCollection("ward_alerts");

const stream = alerts.watch([
  {
    $match: {
      operationType: "insert",
      "fullDocument.severity": "critical"
    }
  }
]);

print("Watching critical ward alerts. Press Ctrl+C to stop.");

try {
  while (stream.hasNext()) {
    const change = stream.next();
    const alert = change.fullDocument;
    printjson({
      ward: alert.ward,
      time: alert.time || alert.createdAt || change.clusterTime,
      alertId: change.documentKey._id
    });
  }
} finally {
  stream.close();
}
