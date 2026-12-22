# Django E-Commerce Portfolio

**Full-stack e-commerce case study · Python, Django, JavaScript, SQLite**

A bilingual gift shop with an Arabic and English storefront and a custom Django admin. Customers browse by occasion, add a personal message and track an order without creating an account. Staff manage the catalog, check payment receipts and move orders through fulfillment.

[Code samples](#code-samples) · [Checkout walkthrough](#checkout-walkthrough) · [Admin screens](#admin-screens) · [العربية](#العربية)

![Arabic storefront with gift categories and a seasonal collection](images/home.jpg)

## Code samples

Start with the tests to see what the checkout must guarantee. These are short, formatted excerpts adapted from the private application. They depend on omitted models, fixtures and browser helpers.

| File | What to look for |
| --- | --- |
| [Checkout tests](samples/checkout_tests.py) | Replaying a request, checking the public response fields and verifying rollback after a rejected cart |
| [Inventory reservation](samples/inventory.py) | Validating JSON quantities, reading the current price and preserving the purchased item's details |
| [Product carousel](samples/product_rail.js) | Measuring card spacing from the DOM and handling Arabic and English scroll directions |

## Checkout walkthrough

**What happens if a customer taps the order button twice?** The client sends a request UUID. Django looks up that UUID before reserving stock. If the first order already exists, the handler returns it. A unique database constraint also prevents two rows from sharing the same request ID.

The regression test starts with four units and submits the same two-unit cart twice. It checks both the HTTP response and the persisted state.

~~~python
first = self.post().json()
self.assertEqual(first, self.post().json())
self.assertEqual(Order.objects.count(), 1)

self.p.refresh_from_db()
self.assertEqual(self.p.stock, 2)
~~~

**What if the price changed?** Consider the test fixture with two gifts priced at EGP 450 each and EGP 25 delivery. The server expects EGP 925. If the browser submits EGP 1, checkout returns HTTP 409. The database transaction rolls back the stock changes, leaving all four units available.

1. The Django view accepts JSON or a multipart request with a receipt. A form validates customer and delivery fields.
2. The order service checks the store, region, payment method and products. It reserves stock and records the title and unit price for each line.
3. The server calculates discounts on merchandise and applies any wallet fee using decimal arithmetic. It compares the result with the submitted total.
4. On success, Django saves the order, audit entry and line items. Notification work is scheduled after commit, so a failed checkout cannot trigger a confirmation.

## Application design

| Layer | Implementation |
| --- | --- |
| Storefront | Django templates, CSS and browser JavaScript. Product rails measure actual card offsets and reverse the scroll coordinate for RTL layouts. |
| HTTP API | Django views return JSON for catalog browsing, coupon validation, checkout and token-based tracking. Tracking omits the customer's address and phone. |
| Persistence | Django ORM and SQLite with immediate write transactions. An order stores historical prices so later catalog edits do not rewrite the purchase. |
| Staff tools | Custom Django admin views for products, order states, invoices, payment review and staff permissions. Cancellation restores reserved stock once. |
| Operations | Waitress, WhiteNoise and GitHub Actions. The private workflow tests pushes to main. VPS deployment remains disabled pending server configuration. |

### Engineering trade-offs

SQLite keeps deployment simple on one host and serializes writers. Django's select_for_update does not provide row locks on SQLite. Before scaling to multiple checkout workers under heavy write traffic, I would measure lock waits and test concurrent reservations against PostgreSQL.

Payment by transfer requires staff to verify a receipt. Uploading an image alone never establishes that funds arrived. The application checks the image dimensions and re-encodes the receipt with Pillow.

### Verification

The private Django suite passed **32 tests** locally. Coverage includes duplicate submissions, invalid totals, inventory restoration, hidden categories and staff permissions. GitHub Actions also passed the verification job. The screenshots below use an isolated demo database.

## Admin screens

![Admin dashboard with order metrics and inventory overview](images/dashboard.jpg)

![Product management with search, stock and price controls](images/products.jpg)

[Staff sign-in](images/login.jpg) · [English mobile view](images/mobile.jpg)

## Storefront gallery

![Bouquet collection and category navigation](images/catalog.jpg)

<img src="images/mobile.jpg" width="300" alt="English storefront on a phone">

---

## العربية

### متجر إلكتروني للهدايا باستخدام Django

دراسة حالة لمشروع متكامل مبني باستخدام Django وJavaScript. يتصفح العميل الهدايا بالعربية أو الإنجليزية، ويضيف رسالة ويختار التوصيل أو الاستلام من المتجر. يتابع طلبه عبر رابط خاص دون إنشاء حساب. يدير الموظفون المنتجات والمخزون والفواتير وحالات الطلب من لوحة الإدارة.

### كيف يحافظ المتجر على صحة الطلب؟

يرسل المتصفح معرّفاً فريداً لكل محاولة شراء. إذا وصل الطلب نفسه مرة أخرى بعد حفظه، يعيد الخادم الطلب السابق. يتحقق [اختبار إعادة الإرسال](samples/checkout_tests.py) من بقاء طلب واحد ومن خصم الكمية مرة واحدة فقط.

يقرأ الخادم السعر والمخزون من قاعدة البيانات ويحفظ اسم المنتج وسعره وقت الشراء. في مثال الاختبار، سعر القطعة 450 جنيهاً والشحن 25 جنيهاً، فيكون ثمن قطعتين مع الشحن 925 جنيهاً. إذا أرسل المتصفح مبلغاً مختلفاً، يتراجع الخادم عن حجز المخزون ويرفض الطلب. يوضح [مقتطف المخزون](samples/inventory.py) فحص الكمية وحفظ تفاصيل البند.

### الواجهة والإدارة

يقيس [شريط المنتجات](samples/product_rail.js) المسافة بين البطاقات عند التصفح ليحدد عدد العناصر التي تتحرك على كل شاشة. يراعي اتجاه العرض من اليمين للعربية ومن اليسار للإنجليزية. وفي لوحة الإدارة يراجع الموظف إيصال التحويل قبل تأكيد الدفع، ويتابع مراحل التنفيذ ويستعيد المخزون عند الإلغاء.

### الاختبارات وحدود التشغيل

نجح 32 اختباراً محلياً، منها اختبارات رفض الأسعار الخاطئة وإخفاء الأقسام وصلاحيات الموظفين. تناسب SQLite التشغيل على خادم واحد مع عدد محدود من عمليات الكتابة المتزامنة. عند ارتفاع الضغط، تكون الخطوة التالية قياس مدة انتظار الطلبات واختبار الحجز المتزامن على PostgreSQL.

هذا المستودع مخصص لعرض العمل. المقتطفات مختصرة وتعتمد على أجزاء من المشروع الخاص، والصور مأخوذة من قاعدة تجريبية مستقلة.
