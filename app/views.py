import logging
from flask import request, redirect, url_for, render_template, flash
from .forms import ContactForm

contact_logger = logging.getLogger("contact_form")
contact_logger.setLevel(logging.INFO)
if not contact_logger.handlers:
    file_handler = logging.FileHandler("contacts.log", encoding="utf-8")
    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    file_handler.setFormatter(formatter)
    contact_logger.addHandler(file_handler)


def register_views(app):
    @app.route('/')
    def resume():
        return render_template('resume.html', title='Резюме — Василь Гавриляк')

    @app.route('/contacts', methods=['GET', 'POST'])
    @app.route('/contact', methods=['GET', 'POST'])
    def contacts():
        form = ContactForm()

        if form.validate_on_submit():
            subject_label = dict(form.subject.choices).get(form.subject.data, form.subject.data)
            contact_logger.info(
                "Нове повідомлення | Name: %s | Email: %s | Phone: %s | Subject: %s | Message: %s",
                form.name.data,
                form.email.data,
                form.phone.data,
                subject_label,
                form.message.data
            )
            flash("Ваше повідомлення успішно відправлено та записано в журнал!", "success")
            return redirect(url_for('contacts'))

        if request.method == 'POST':
            flash("Помилка при відправці форми. Перевірте правильність заповнення полів.", "danger")

        return render_template('contacts.html', title='Контакти', form=form)

    @app.route('/homepage')
    def home():
        agent = request.user_agent
        return render_template('homepage.html', title='Homepage', agent=agent)