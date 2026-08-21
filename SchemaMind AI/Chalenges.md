Bhai **abhi coding start mat karo.** Jo client ne diya hai, usse lagta hai requirement sirf "CSV mapping" hai, lekin actual project usse bahut bada nikal sakta hai. Agar tum pehle questions clear nahi karoge, to beech mein 20 baar requirements change hongi.

Main ise **Requirement Discovery Phase** bolta hu.

---

# 🚨 Sabse Pehle Challenges Jo Aa Sakte Hain

## 1. Header Mapping Challenge ⭐⭐⭐⭐⭐

Example

```text
Supplier

Price
```

```text
Shopify

Variant Price
```

Easy.

Lekin

```text
Supplier

Selling Price
```

```text
Shopify

Variant Price
```

Ab?

Aur

```text
Supplier

MRP
```

↓

Shopify

Compare At Price

Ya

Variant Price?

Ye business decision hai.

---

## 2. Extra Columns

Supplier

```
Warehouse

GST

Purchase Price

Internal Note
```

Shopify me nahi.

Question

Ignore?

Ya

Metafield banana hai?

---

## 3. Missing Required Fields

Example

Supplier me

```
Status
```

nahi.

To

```
Draft
```

rakhe?

Ya

```
Active
```

Ya

Publish = FALSE?

Ye client batayega.

---

# 4. Duplicate SKU

Example

```
SKU001

Football
```

```
SKU001

Cricket Bat
```

Question

New SKU generate kare?

Ya

Reject kare?

Ya

QA Report me dikhaye?

---

# 5. Duplicate Product

Ye sabse dangerous hai.

Question

Duplicate kis basis pe?

Example

Compare

```
Handle

SKU

Title

Vendor

Barcode

Image

Variant

Price

Weight

Option
```

Kitne fields?

5?

8?

10?

---

# 6. Images

Supplier

```
image1,image2,image3
```

Shopify

Multiple rows.

Automatically split karna?

---

# 7. Product Variants

Ye bahut bada challenge hai.

Example

```
Football

Red

Blue

Green
```

Ye

3 rows

banegi.

Ya

1 row?

---

# 8. Inventory

Supplier

```
Stock
```

Shopify

```
Variant Inventory Qty
```

Map?

---

# 9. Weight

Supplier

```
1KG
```

```
1000 Gram
```

```
0.5 kg
```

Normalize?

---

# 10. HTML Description

Supplier

Plain Text

Shopify

Body HTML

Convert?

---

# 11. Existing Products

Question

Agar

Shopify me

already product hai

Same Handle

To

Update?

Ya

Skip?

Ya

Error?

---

# 12. Performance

10,000 Products

Memory?

Streaming?

Progress?

---

# 13. Weekly Import

Ye future requirement hai.

Question

Har week

same mapping

reuse hogi?

---

# 📋 Client Se Puchhne Wale Questions

## A. Business Rules

1. Duplicate Product kis basis par maana jaye?

   * SKU?
   * Handle?
   * Title?
   * Ya multiple fields?

2. Duplicate SKU mile aur product different ho to?

   * Auto generate new SKU?
   * Skip?
   * Report only?

3. Missing required fields ke default values kya honge?

   * Status = Draft?
   * Inventory = 0?
   * Published = False?

4. Extra supplier columns ko ignore karna hai ya custom metafields banana hain?

---

## B. Mapping Rules

5. Kya future me bhi same supplier hi CSV dega?

6. Kya mapping permanently save karni hai?

7. Agar supplier naye columns add kare to?

   * Auto detect?
   * QA warning?

---

## C. Import Rules

8. Final output sirf CSV chahiye ya Shopify import bhi karna hai?

9. Existing products update karne hain ya naye create?

10. Import ke baad support chahiye?

---

## D. Data Rules

11. Images multiple URLs me hongi ya single?

12. Variants ka format fixed hai?

13. Barcode mandatory hai?

14. Weight unit hamesha same hogi?

15. Currency fixed hai?

---

## E. Scale

16. Average CSV size kitni hoti hai?

* 5k?
* 10k?
* 50k?

17. Ek baar me kitni CSV upload hongi?

---

## F. QA Rules

18. Confidence score kitna ho to duplicate remove kare?

* 100%
* 95%
* Sirf exact match?

19. Kaun se errors auto-fix honge aur kaun se sirf report me dikhane hain?

---

# 🔥 Ek Bahut Important Question (Jo Aksar Log Bhool Jaate Hain)

Ye zarur puchhna:

> **"Agar kisi row ko system automatically fix nahi kar paata (for example ambiguous mapping, conflicting data, ya invalid values), to aap chahte hain us row ko skip kiya jaye, error report me dikhaya jaye, ya poora import process stop ho?"**

Ye question bahut important hai, kyunki isse tumhara error-handling architecture decide hoga.

---

# 📌 Meri Advice

**Coding shuru karne se pehle client se 4 documents final kara lo:**

1. **Header Mapping Rules** (Kaunsa supplier field kis Shopify field me jayega)
2. **Validation Rules** (Kaun se fields required hain, default values kya hongi)
3. **Duplicate Rules** (Kitne fields compare honge, kab remove hoga, kab SKU regenerate hoga)
4. **Transformation Rules** (Weight, currency, booleans, images, HTML, variants ka conversion kaise hoga)

Ye 4 documents clear ho gaye, to project ka **80% risk khatam** ho jayega aur development beech me rukega nahi.
