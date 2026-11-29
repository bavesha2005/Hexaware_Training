// Run with: mongosh "mongodb://localhost:27017/?replicaSet=rs0" watch_changes.js
// Watches updates to the price field in the products collection.

const database = db.getSiblingDB("retail");
const products = database.getCollection("products");

const changeStream = products.watch(
  [
    {
      $match: {
        operationType: "update",
        "updateDescription.updatedFields.price": { $exists: true }
      }
    }
  ],
  { fullDocument: "updateLookup" }
);

print("Watching price changes in retail.products. Press Ctrl+C to stop.");

try {
  while (changeStream.hasNext()) {
    const change = changeStream.next();
    printjson({
      productId: change.documentKey._id,
      newPrice: change.fullDocument ? change.fullDocument.price : "document unavailable",
      changedAt: change.clusterTime,
      changedFields: change.updateDescription.updatedFields
    });
  }
} finally {
  changeStream.close();
}
