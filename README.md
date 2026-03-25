# Azure Cloud Labs

A series of cloud computing labs exploring different Azure services and architectures, from simple microservices to distributed serverless pipelines.

---

## Part 1 — Numerical Integration Microservice

A Flask-based microservice that performs numerical integration over a given interval using the rectangle method.

### What it does
- Accepts a lower and upper bound via URL: `/numericalintegralservice/<lower>/<upper>`
- Computes the integral for N = 10, 100, 1k, 10k, 100k, 1M subintervals
- Returns results and computation time for each N as JSON
- Load-tested with Locust

---

## Part 2 — Azure Functions (Serverless Scaling)

The same numerical integration service deployed as an Azure Function, enabling automatic scaling without managing infrastructure.

### What it does
- Exposes the same integration endpoint as an Azure HTTP-triggered function
- Scales automatically based on incoming load
- Load-tested with Locust against the Azure Function endpoint

---

## Part 3 — MapReduce with Azure Durable Functions

A distributed MapReduce pipeline implemented using Azure Durable Functions and Azure Blob Storage, used to perform word count on a set of input documents.

### Architecture

```
HTTP Trigger
     │
     ▼
MasterOrchestrator
     │
     ├──► GetInputDataFn   (reads files from Azure Blob Storage)
     │
     ├──► Mapper × N       (fan-out: tokenizes lines into <word, 1> pairs)
     │
     ├──► Shuffler         (groups values by key: <word, [1,1,1,...]>)
     │
     └──► Reducer × N      (fan-out: sums values per word)
```

### What it does
- `GetInputDataFn`: reads text files from Azure Blob Storage, splits into `(line_offset, line)` pairs
- `Mapper`: tokenizes each line, produces `[(word, 1), ...]`
- `Shuffler`: groups mapper outputs by word
- `Reducer`: sums counts per word, produces final `{word: count}` result
- Uses fan-out/fan-in pattern for parallel execution of mappers and reducers

---

