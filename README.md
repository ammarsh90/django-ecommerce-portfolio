# بنفسج | Banafsaj Gifts

متجر هدايا بالعربية والإنجليزية. يختار الزائر الهدية حسب المناسبة والميزانية، ويضيف رسالة للمستلم ويتابع الطلب من المتصفح. يدير الفريق المنتجات والمخزون والطلبات من لوحة واحدة.

![الواجهة العربية](images/home.jpg)

## تصفح الأقسام

![بوكيهات الورد](images/catalog.jpg)

<details><summary>النسخة الإنجليزية على الهاتف</summary>

<img src="images/mobile.jpg" width="340" alt="Mobile storefront">

</details>

## لوحة الإدارة

تعرض لوحة المتابعة الطلبات وحالة المخزون. يمكن للفريق البحث بالكود وتعديل الأسعار والكميات من قائمة المنتجات.

![لوحة المتابعة](images/dashboard.jpg)
![إدارة المنتجات](images/products.jpg)

[صورة تسجيل الدخول](images/login.jpg)

## كيف يعمل المتجر؟

يخدم Django صفحات HTML وواجهات JSON، وتدير JavaScript التفاعل مع السلة. يحجز الخادم المخزون عند إنشاء الطلب ويعيده عند الإلغاء. يدعم المتجر الدفع عند الاستلام ومراجعة إيصالات التحويل يدوياً.

### التحقق من الخصم

يبحث الخادم عن كوبون نشط بعد توحيد حالة الأحرف ويتحقق من نطاق الخصم.

~~~python
def coupon_percent(code):
    if not code:return 0
    if not isinstance(code,str) or len(code)>35:raise ValidationError('coupon')
    item=Coupon.objects.filter(active=True,code=code.strip().upper(),percent__range=(1,100)).first()
    if not item:raise ValidationError('coupon')
    return item.percent
~~~

### تجهيز صورة الإيصال

يفحص التطبيق حجم الملف وأبعاد الصورة، ثم يضبط اتجاهها ويعيد ترميزها قبل الحفظ.

~~~python
def payment_image(file):
    if not file or file.size>4*1024*1024:raise ValidationError('receipt')
    try:
        with Image.open(file,formats=['JPEG','PNG','WEBP']) as im:
            if im.width*im.height>16000000:raise ValidationError('receipt')
            im.thumbnail((1800,1800))
            output=BytesIO()
            ImageOps.exif_transpose(im).convert('RGB').save(output,'JPEG',quality=90)
            return output.getvalue()
    except (OSError,ValueError,Image.DecompressionBombError):
        raise ValidationError('receipt')
~~~

هذه مقتطفات من التطبيق تعتمد على نماذجه ومكتباته. الصور مأخوذة من بيئة عرض منفصلة. الكود الكامل وبيانات التشغيل خاصة.
