# Migration toolkit

Two self-contained pieces I use when moving a store to Shopify from another platform. No credentials live in this folder. The catalogue importer reads the store and token from environment variables, never from the code.

## 301 redirects

Turns a source URL export into a Shopify redirect import CSV. It strips the scheme and host, forces a leading slash, drops a trailing slash, removes duplicates and rows whose source and target are identical, and sorts the result.

```
cd migration/redirects
python3 generate_redirects.py sample_source_urls.csv
python3 generate_redirects.py sample_source_urls.csv -o redirects.csv
```

Input needs a `source` column and a `target` column (aliases accepted: `from`/`to`, `old_url`/`new_url`, `url`/`handle`). Output is `Redirect from,Redirect to`, the format Shopify's bulk redirect import expects.

## Catalogue bulk import

A GraphQL Admin API flow that imports products in bulk instead of one request per product.

- `product_set.graphql` is the `productSet` mutation.
- `products.sample.jsonl` is one JSON line per product, the variable set for each mutation call.
- `bulk_import.py` runs the full flow: `stagedUploadsCreate` to get an upload target, uploads the JSONL, `bulkOperationRunMutation` to run `productSet` over every line, then polls `currentBulkOperation` until it finishes.

```
export SHOPIFY_STORE="your-store.myshopify.com"
export SHOPIFY_ADMIN_TOKEN="..."
cd migration/catalog
python3 bulk_import.py products.sample.jsonl
```

The token comes from the environment on purpose. Do not paste it into the file or the command history.
