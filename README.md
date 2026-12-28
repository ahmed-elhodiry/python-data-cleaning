# python-data-cleaning

سكربت بايثون ينظّف ملف مبيعات CSV مليء بالأخطاء، ويخرج ملف نظيف مع تقرير بكل حاجة اتصلحت.
A small Python script that cleans a messy sales CSV and writes a clean file plus a report of every fix.

**Before: 171 raw rows. After: 143 clean rows.**
**قبل: 171 صف خام. بعد: 143 صف نظيف.**

---

## العربية

### إيه اللي بيعمله السكربت
بياخد ملف CSV فيه بيانات مبيعات مكتوبة بإيدين مختلفين، ويطلّع منه:
- `sample_sales_clean.csv` : نفس البيانات بعد التنظيف، بنفس الأعمدة مع عمود إضافي اسمه `review_flag`.
- `cleaning_report.md` : تقرير فيه عدد الصفوف قبل وبعد، وعدد كل نوع إصلاح.

### البيانات اللي في الريبو
`sample_sales_raw.csv` بيانات **اصطناعية** مولّدة للعرض فقط، مش بيانات عميل حقيقي ولا بيانات شركة حقيقية. الغرض منها إنها تعيد نفس شكل الملفات المتسخة اللي بتوصل من أنظمة مختلفة، عشان السكربت يبقى قابل للتشغيل والتجربة من غير أي بيانات خاصة.

### الأخطاء اللي بيعالجها
| المشكلة | الحل |
| --- | --- |
| صفوف فاضية | بتتشال |
| صفوف مكررة حرفياً | بتتشال (بنسيب نسخة واحدة) |
| مسافات زيادة في الأسماء والمدن | بتتشال المسافات من الأول والآخر، والمسافات المتكررة جوه النص بتتحول لمسافة واحدة |
| أرقام مخزّنة كنص (`1,200` ، `$1,085.57` ، `12.0`) | بتتحول لأرقام حقيقية |
| تواريخ بصيغ مختلفة (`2026-03-04` ، `04/03/2026` ، `Mar 4, 2026` ، `4 March 2026`) | بتتوحّد كلها على `yyyy-mm-dd` |
| أسماء المدن مكتوبة بأكثر من طريقة (`cairo` ، `CAIRO` ، `القاهرة` ، `El Mansoura` ، `alex.`) | بتتوحّد على اسم واحد لكل مدينة |
| كميات سالبة أو صفر | بتتحفظ زي ما هي وبتتعلّم في عمود `review_flag` عشان تتراجع، مش بتتشال |

### الأرقام من آخر تشغيل على ملف العينة
- صفوف خام: 171
- صفوف فاضية اتشالت: 12
- صفوف مكررة اتشالت: 16
- **صفوف نظيفة: 143**
- خلايا اتشالت منها مسافات زيادة: 45
- خلايا أرقام مكتوبة كنص اتحولت لأرقام: 23
- تواريخ اتكتبت من جديد بصيغة `yyyy-mm-dd`: 26
- أسماء مدن اتوحّدت: 19
- صفوف متعلّمة بكمية سالبة: 9
- صفوف متعلّمة بكمية صفر: 6

### طريقة التشغيل
محتاج Python 3.8 أو أحدث. السكربت بيستخدم المكتبة القياسية بس، مفيش أي مكتبة خارجية.

```bash
python3 clean_sales.py sample_sales_raw.csv
```

أو بأسماء ملفات مخصصة:

```bash
python3 clean_sales.py sample_sales_raw.csv --out clean.csv --report report.md
```

### شكل الملف المطلوب
الملف لازم يكون فيه الأعمدة دي بنفس الأسماء:

```
order_id,order_date,customer_name,city,product,quantity,unit_price
```

### الملفات
```
clean_sales.py           السكربت
sample_sales_raw.csv     بيانات العينة قبل التنظيف (171 صف)
sample_sales_clean.csv   الناتج بعد التنظيف (143 صف)
cleaning_report.md       تقرير التنظيف
```

---

## English

### What the script does
It reads a sales CSV that was typed and exported by several people and systems, and writes:
- `sample_sales_clean.csv`: the same rows after cleaning, with an extra `review_flag` column.
- `cleaning_report.md`: a report with the row counts before and after, and a count for each kind of fix.

### About the sample data
`sample_sales_raw.csv` is **synthetic**. It was generated for demonstration only. It is not a client's data and not a real company's data. It reproduces the same shape of mess that real exports arrive with, so the script can be run and tested without using anything private.

### Problems it handles
| Problem | What the script does |
| --- | --- |
| Empty rows | dropped |
| Exact duplicate rows | dropped, one copy kept |
| Extra spaces in names and cities | trimmed at both ends, repeated spaces inside collapsed to one |
| Numbers stored as text (`1,200`, `$1,085.57`, `12.0`) | converted to real numbers |
| Dates in several formats (`2026-03-04`, `04/03/2026`, `Mar 4, 2026`, `4 March 2026`) | rewritten as `yyyy-mm-dd` |
| City names written several ways (`cairo`, `CAIRO`, `القاهرة`, `El Mansoura`, `alex.`) | mapped to one canonical name per city |
| Negative and zero quantities | kept, and marked in `review_flag` for review instead of being deleted |

### Numbers from the last run on the sample
- Raw rows: 171
- Empty rows removed: 12
- Duplicate rows removed: 16
- **Clean rows: 143**
- Cells with extra spaces trimmed: 45
- Numbers stored as text converted: 23
- Dates rewritten as `yyyy-mm-dd`: 26
- City names standardised: 19
- Rows flagged with a negative quantity: 9
- Rows flagged with a zero quantity: 6

### How to run
Python 3.8 or newer. Standard library only, no dependencies.

```bash
python3 clean_sales.py sample_sales_raw.csv
```

Or with your own file names:

```bash
python3 clean_sales.py sample_sales_raw.csv --out clean.csv --report report.md
```

### Expected input columns
```
order_id,order_date,customer_name,city,product,quantity,unit_price
```

### Files
```
clean_sales.py           the script
sample_sales_raw.csv     sample data before cleaning (171 rows)
sample_sales_clean.csv   output after cleaning (143 rows)
cleaning_report.md       the cleaning report
```

### Notes
- Slashed dates are read day-first (`dd/mm/yyyy`). That is stated here so the rule is not hidden in the code.
- Rows that cannot be parsed are never dropped silently. A row with an unreadable date or number is counted in the report, and the report has its own section for it.
- `review_flag` is left empty on rows that need no review.


---

## الترخيص / License

MIT — see [LICENSE](LICENSE).
