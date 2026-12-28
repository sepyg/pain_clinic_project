{% extends "base.html" %}

{% block content %}
<section class="max-w-4xl mx-auto px-6 py-20 text-center" x-data="{ open: false }">
  <span class="inline-block px-4 py-1.5 rounded-full bg-teal-50 text-clinic-primary text-sm font-medium mb-4">
    مرحله ۲ با موفقیت راه‌اندازی شد
  </span>
  <h1 class="text-3xl md:text-5xl font-bold text-slate-900 leading-tight mb-6">
    کلینیک درد دکتر محمدحسین قدرتی — تبریز
  </h1>
  <p class="text-lg text-slate-600 mb-8">
    درمان غیرجراحی دیسک کمر، آرتروز زانو با PRP و اوزون‌تراپی
  </p>
  <button
    @click="open = !open"
    class="px-6 py-3 rounded-xl bg-clinic-primary hover:bg-clinic-dark text-white font-medium transition cursor-pointer">
    تست تعامل Alpine.js
  </button>
  <p x-show="open" x-transition class="mt-4 text-sm text-teal-700">
    فونت وزیرمتن، Tailwind RTL و Alpine.js به درستی کار می‌کنند!
  </p>
</section>
{% endblock %}