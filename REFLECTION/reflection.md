# Five-Line Reflection

In U1, I described the reconciler as a periodic checker.
After reading the real code, I was wrong: DynamoDB Streams trigger reconciliation as task state changes.
This showed me that polling is not only slower; it can increase duplicate-start and race risks at scale.
The AI solution in J1 made the same mistake, so a confident answer was not enough evidence.
If I rewrote U1, I would begin with `DynamoDBStreamEvent` and verify locking and build/PR success conditions before trusting the design.
