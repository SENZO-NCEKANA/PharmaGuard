# Sample packaging images

Use these two look-alike-style labels to test **Packaging Analysis** (`/features/packaging`):

| File | Product |
|------|---------|
| `med-product-a-painbloc.png` | PainBloc — Paracetamol 500mg |
| `med-product-b-painblock-extra.png` | PainBlock Extra — Paracetamol 500mg |

1. Open [Packaging Analysis](http://localhost:3000/features/packaging)
2. Upload **Product A** → `med-product-a-painbloc.png`
3. Upload **Product B** → `med-product-b-painblock-extra.png`
4. Click **Compare packaging**

With `DEMO_MODE=true`, mock OCR returns similar label text so you should see a meaningful similarity result.
