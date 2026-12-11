from datetime import datetime, date, timezone

import streamlit as st

from core.config import (
    APP_NAME,
    APP_VERSION,
    APP_DESCRIPTION
)

from database.connection import SessionLocal

from database.models import (
    Business,
    Customer,
    Employee,
    Service,
    FinancialAlert
)

from modules.businesses import (
    create_business,
    get_all_businesses
)

from modules.customers import (
    create_customer,
    get_all_customers
)

from modules.employees import create_employee

from modules.services import create_service

from modules.appointments import (
    create_appointment,
    get_all_appointments,
    update_appointment_status
)

from modules.incomes import (
    create_income,
    get_all_incomes,
    delete_income
)

from modules.expenses import (
    create_expense,
    get_all_expenses,
    delete_expense
)

from modules.monitoring import (
    get_monitoring_dashboard_data
)

from modules.automatic_alerts import (
    generate_automatic_financial_alert
)

from modules.risk_analysis import (
    evaluate_financial_risk,
    generate_financial_recommendations
)

from ml.predict_risk import predict_financial_risk

from modules.financial_analysis import (
    get_financial_summary,
    get_income_by_category,
    get_expenses_by_category
)

import plotly.express as px


# ==================================================
# 1. CONFIGURACION GENERAL
# ==================================================

st.set_page_config(
    page_title=APP_NAME,
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# 2. ESTILOS VISUALES
# ==================================================

st.markdown("""
<style>

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

h1, h2, h3 {
    color: #17324d;
}

div.stButton > button,
div.stFormSubmitButton > button {
    width: 100%;
}

@media (max-width: 768px) {

    .block-container {
        padding: 1rem 0.8rem 2rem 0.8rem;
    }

    h1 {
        font-size: 1.8rem;
    }

    h2 {
        font-size: 1.4rem;
    }

    h3 {
        font-size: 1.15rem;
    }

}

</style>
""", unsafe_allow_html=True)


# ==================================================
# 3. ENCABEZADO
# ==================================================

st.title("🏢 SMARTBIZ AI")

st.caption(APP_DESCRIPTION)
st.caption(f"Version {APP_VERSION}")

st.divider()


# ==================================================
# 4. MENU PRINCIPAL
# ==================================================

st.sidebar.title("SMARTBIZ AI")

st.sidebar.caption(
    "Sistema inteligente de gestion empresarial"
)

menu = st.sidebar.radio(
    "MENU PRINCIPAL",
    [
        "Dashboard",
        "Negocios",
        "Clientes",
        "Empleados",
        "Servicios",
        "Citas",
        "Ingresos",
        "Egresos",
        "Analisis financiero",
        "Inteligencia artificial",
        "Alertas financieras"
    ]
)


# ==================================================
# 5. FUNCION DE CONSULTA DEL DASHBOARD
# ==================================================

def load_dashboard_data():

    db = SessionLocal()

    try:

        business = db.query(Business).filter(
            Business.is_active.is_(True)
        ).first()

        if business is None:
            return None, None

        dashboard = get_monitoring_dashboard_data(
            db,
            business.id
        )

        return business, dashboard

    finally:
        db.close()


# ==================================================
# 6. DASHBOARD PRINCIPAL
# ==================================================

if menu == "Dashboard":

    st.header("Panel principal")

    st.write(
        "Bienvenido a SMARTBIZ AI. "
        "Consulta la informacion de tu negocio."
    )

    try:

        business, dashboard = load_dashboard_data()

        if business is None:

            st.warning(
                "Todavia no hay negocios activos registrados."
            )

            st.info(
                "Ingresa a la seccion Negocios para registrar "
                "el primer negocio."
            )

        else:

            st.subheader(
                f"Negocio: {business.business_name}"
            )

            finances = dashboard["finances"]
            alerts = dashboard["alerts"]

            col1, col2, col3, col4 = st.columns(4)

            with col1:

                st.metric(
                    "Ingresos",
                    f"$ {finances['total_income']:,.0f} COP"
                )

            with col2:

                st.metric(
                    "Egresos",
                    f"$ {finances['total_expenses']:,.0f} COP"
                )

            with col3:

                st.metric(
                    "Balance",
                    f"$ {finances['balance']:,.0f} COP"
                )

            with col4:

                st.metric(
                    "Alertas pendientes",
                    alerts["pending_alerts"]
                )

            st.divider()

            st.subheader("Resumen de alertas")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Total de alertas",
                alerts["total_alerts"]
            )

            col2.metric(
                "Alertas criticas",
                alerts["critical_alerts"]
            )

            col3.metric(
                "Alertas resueltas",
                alerts["resolved_alerts"]
            )

            st.divider()

            st.subheader("Alertas recientes")

            recent_alerts = dashboard["recent_alerts"]

            if recent_alerts:

                for alert in recent_alerts:

                    st.warning(
                        f"{alert.title} | "
                        f"Gravedad: {alert.severity} | "
                        f"Estado: {alert.status}"
                    )

            else:

                st.success(
                    "No hay alertas registradas."
                )

    except Exception as error:

        st.error(
            f"No fue posible cargar el dashboard: {error}"
        )


# ==================================================
# 7. GESTION DE NEGOCIOS
# ==================================================

elif menu == "Negocios":

    st.header("Gestion de negocios")

    st.write(
        "Registra y consulta los negocios "
        "administrados por SMARTBIZ AI."
    )

    db = SessionLocal()

    try:

        st.subheader("Registrar nuevo negocio")

        with st.form("business_registration_form"):

            business_name = st.text_input(
                "Nombre del negocio *"
            )

            sector = st.text_input(
                "Sector del negocio *"
            )

            email = st.text_input(
                "Correo electronico"
            )

            phone = st.text_input(
                "Telefono"
            )

            address = st.text_area(
                "Direccion"
            )

            currency = st.selectbox(
                "Moneda",
                ["COP", "USD", "EUR"]
            )

            submitted = st.form_submit_button(
                "Guardar negocio",
                use_container_width=True
            )

            if submitted:

                if not business_name.strip():

                    st.error(
                        "El nombre del negocio es obligatorio."
                    )

                elif not sector.strip():

                    st.error(
                        "El sector del negocio es obligatorio."
                    )

                else:

                    try:

                        business = create_business(
                            db=db,
                            business_name=business_name.strip(),
                            sector=sector.strip(),
                            phone=phone.strip() or None,
                            email=email.strip() or None,
                            address=address.strip() or None,
                            currency=currency
                        )

                        st.success(
                            f"Negocio registrado correctamente. "
                            f"ID: {business.id}"
                        )

                        st.rerun()

                    except Exception as error:

                        db.rollback()

                        st.error(
                            f"Error al registrar el negocio: {error}"
                        )

        st.divider()

        st.subheader("Negocios registrados")

        businesses = get_all_businesses(db)

        if businesses:

            for business in businesses:

                with st.container(border=True):

                    st.markdown(
                        f"### {business.business_name}"
                    )

                    st.write(
                        f"**Sector:** {business.sector}"
                    )

                    st.write(
                        f"**Correo:** {business.email or 'No registrado'}"
                    )

                    st.write(
                        f"**Telefono:** {business.phone or 'No registrado'}"
                    )

                    st.write(
                        f"**Direccion:** {business.address or 'No registrada'}"
                    )

                    st.write(
                        f"**Moneda:** {business.currency}"
                    )

                    st.write(
                        f"**Estado:** "
                        f"{'Activo' if business.is_active else 'Inactivo'}"
                    )

        else:

            st.info(
                "Todavia no hay negocios registrados."
            )

    except Exception as error:

        st.error(
            f"Error en la gestion de negocios: {error}"
        )

    finally:

        db.close()


# ==================================================
# 8. GESTION DE CLIENTES
# ==================================================

elif menu == "Clientes":

    st.header("Gestion de clientes")

    st.write(
        "Registra y administra los clientes "
        "de cada negocio."
    )

    db = SessionLocal()

    try:

        businesses = db.query(Business).filter(
            Business.is_active.is_(True)
        ).order_by(Business.business_name).all()

        if not businesses:

            st.warning(
                "Primero debes registrar un negocio."
            )

        else:

            business_options = {
                f"{business.business_name} (ID: {business.id})":
                business.id
                for business in businesses
            }

            selected_business = st.selectbox(
                "Selecciona el negocio",
                list(business_options.keys())
            )

            business_id = business_options[selected_business]

            st.divider()

            st.subheader("Registrar nuevo cliente")

            with st.form("customer_registration_form"):

                full_name = st.text_input(
                    "Nombre completo *"
                )

                phone = st.text_input(
                    "Telefono *"
                )

                email = st.text_input(
                    "Correo electronico"
                )

                notes = st.text_area(
                    "Observaciones"
                )

                submitted = st.form_submit_button(
                    "Guardar cliente",
                    use_container_width=True
                )

                if submitted:

                    if not full_name.strip():

                        st.error(
                            "El nombre del cliente es obligatorio."
                        )

                    elif not phone.strip():

                        st.error(
                            "El telefono del cliente es obligatorio."
                        )

                    else:

                        try:

                            customer = create_customer(
                                db=db,
                                business_id=business_id,
                                full_name=full_name.strip(),
                                phone=phone.strip(),
                                email=email.strip() or None,
                                notes=notes.strip() or None
                            )

                            st.success(
                                f"Cliente registrado correctamente. "
                                f"ID: {customer.id}"
                            )

                            st.rerun()

                        except Exception as error:

                            db.rollback()

                            st.error(
                                f"Error al registrar cliente: {error}"
                            )

            st.divider()

            st.subheader("Clientes registrados")

            customers = get_all_customers(
                db,
                business_id
            )

            if customers:

                st.write(
                    f"Total de clientes: {len(customers)}"
                )

                for customer in customers:

                    with st.container(border=True):

                        st.markdown(
                            f"### {customer.full_name}"
                        )

                        st.write(
                            f"**Telefono:** {customer.phone}"
                        )

                        st.write(
                            f"**Correo:** "
                            f"{customer.email or 'No registrado'}"
                        )

                        st.write(
                            f"**Observaciones:** "
                            f"{customer.notes or 'Sin observaciones'}"
                        )

            else:

                st.info(
                    "Este negocio todavia no tiene clientes registrados."
                )

    except Exception as error:

        st.error(
            f"Error en la gestion de clientes: {error}"
        )

    finally:

        db.close()
        # ==================================================
# 9. GESTION DE EMPLEADOS
# ==================================================

elif menu == "Empleados":

    st.header("Gestion de empleados")

    st.write(
        "Registra y administra el personal "
        "de cada negocio."
    )

    db = SessionLocal()

    try:

        businesses = db.query(Business).filter(
            Business.is_active.is_(True)
        ).order_by(Business.business_name).all()

        if not businesses:

            st.warning(
                "Primero debes registrar un negocio."
            )

        else:

            business_options = {
                f"{business.business_name} (ID: {business.id})":
                business.id
                for business in businesses
            }

            selected_business = st.selectbox(
                "Selecciona el negocio",
                list(business_options.keys())
            )

            business_id = business_options[selected_business]

            st.divider()

            st.subheader("Registrar nuevo empleado")

            with st.form("employee_registration_form"):

                full_name = st.text_input(
                    "Nombre completo *"
                )

                phone = st.text_input(
                    "Telefono"
                )

                position = st.text_input(
                    "Cargo o puesto"
                )

                submitted = st.form_submit_button(
                    "Guardar empleado",
                    use_container_width=True
                )

                if submitted:

                    if not full_name.strip():

                        st.error(
                            "El nombre del empleado es obligatorio."
                        )

                    else:

                        try:

                            employee = create_employee(
                                db=db,
                                business_id=business_id,
                                full_name=full_name.strip(),
                                phone=phone.strip() or None,
                                position=position.strip() or None
                            )

                            st.success(
                                f"Empleado registrado correctamente. "
                                f"ID: {employee.id}"
                            )

                            st.rerun()

                        except Exception as error:

                            db.rollback()

                            st.error(
                                f"Error al registrar empleado: {error}"
                            )

            st.divider()

            st.subheader("Empleados registrados")

            employees = db.query(Employee).filter(
                Employee.business_id == business_id,
                Employee.is_active.is_(True)
            ).order_by(Employee.id.desc()).all()

            if employees:

                st.write(
                    f"Total de empleados: {len(employees)}"
                )

                for employee in employees:

                    with st.container(border=True):

                        st.markdown(
                            f"### {employee.full_name}"
                        )

                        st.write(
                            f"**Telefono:** "
                            f"{employee.phone or 'No registrado'}"
                        )

                        st.write(
                            f"**Cargo:** "
                            f"{employee.position or 'No especificado'}"
                        )

            else:

                st.info(
                    "Este negocio todavia no tiene empleados registrados."
                )

    except Exception as error:

        st.error(
            f"Error en la gestion de empleados: {error}"
        )

    finally:

        db.close()


# ==================================================
# 10. GESTION DE SERVICIOS
# ==================================================

elif menu == "Servicios":

    st.header("Gestion de servicios")

    st.write(
        "Registra y administra los servicios "
        "ofrecidos por cada negocio."
    )

    db = SessionLocal()

    try:

        businesses = db.query(Business).filter(
            Business.is_active.is_(True)
        ).order_by(Business.business_name).all()

        if not businesses:

            st.warning(
                "Primero debes registrar un negocio."
            )

        else:

            business_options = {
                f"{business.business_name} (ID: {business.id})":
                business.id
                for business in businesses
            }

            selected_business = st.selectbox(
                "Selecciona el negocio",
                list(business_options.keys())
            )

            business_id = business_options[selected_business]

            st.divider()

            st.subheader("Registrar nuevo servicio")

            with st.form("service_registration_form"):

                service_name = st.text_input(
                    "Nombre del servicio *",
                    placeholder="Ejemplo: Lavado premium"
                )

                price = st.number_input(
                    "Precio (COP) *",
                    min_value=0.0,
                    value=0.0,
                    step=5000.0
                )

                duration_minutes = st.number_input(
                    "Duracion en minutos *",
                    min_value=1,
                    value=60,
                    step=15
                )

                category = st.text_input(
                    "Categoria",
                    placeholder="Ejemplo: Lavado"
                )

                description = st.text_area(
                    "Descripcion del servicio"
                )

                submitted = st.form_submit_button(
                    "Guardar servicio",
                    use_container_width=True
                )

                if submitted:

                    if not service_name.strip():

                        st.error(
                            "El nombre del servicio es obligatorio."
                        )

                    else:

                        try:

                            service = create_service(
                                db=db,
                                business_id=business_id,
                                service_name=service_name.strip(),
                                price=float(price),
                                duration_minutes=int(duration_minutes),
                                category=category.strip() or None,
                                description=description.strip() or None
                            )

                            st.success(
                                f"Servicio registrado correctamente. "
                                f"ID: {service.id}"
                            )

                            st.rerun()

                        except Exception as error:

                            db.rollback()

                            st.error(
                                f"No fue posible registrar el servicio: {error}"
                            )

            st.divider()

            st.subheader("Servicios registrados")

            services = db.query(Service).filter(
                Service.business_id == business_id,
                Service.is_active.is_(True)
            ).order_by(Service.id.desc()).all()

            if services:

                st.write(
                    f"Total de servicios: {len(services)}"
                )

                for service in services:

                    with st.container(border=True):

                        st.markdown(
                            f"### {service.service_name}"
                        )

                        col1, col2 = st.columns(2)

                        with col1:

                            st.write(
                                f"**Precio:** "
                                f"$ {service.price:,.0f} COP"
                            )

                            st.write(
                                f"**Duracion:** "
                                f"{service.duration_minutes} minutos"
                            )

                        with col2:

                            st.write(
                                f"**Categoria:** "
                                f"{service.category or 'Sin categoria'}"
                            )

                            st.write(
                                f"**Descripcion:** "
                                f"{service.description or 'Sin descripcion'}"
                            )

            else:

                st.info(
                    "Este negocio todavia no tiene servicios registrados."
                )

    except Exception as error:

        st.error(
            f"Error en la gestion de servicios: {error}"
        )

    finally:

        db.close()
        # ==================================================
# 11. GESTION DE CITAS
# ==================================================

elif menu == "Citas":

    st.header("Gestion de citas")

    st.write(
        "Programa, consulta y administra las citas "
        "de cada negocio."
    )

    db = SessionLocal()

    try:

        businesses = db.query(Business).filter(
            Business.is_active.is_(True)
        ).order_by(Business.business_name).all()

        if not businesses:

            st.warning(
                "Primero debes registrar un negocio."
            )

        else:

            business_options = {
                f"{business.business_name} (ID: {business.id})":
                business.id
                for business in businesses
            }

            selected_business = st.selectbox(
                "Selecciona el negocio",
                list(business_options.keys()),
                key="appointment_business"
            )

            business_id = business_options[selected_business]

            customers = db.query(Customer).filter(
                Customer.business_id == business_id
            ).order_by(Customer.full_name).all()

            employees = db.query(Employee).filter(
                Employee.business_id == business_id,
                Employee.is_active.is_(True)
            ).order_by(Employee.full_name).all()

            services = db.query(Service).filter(
                Service.business_id == business_id,
                Service.is_active.is_(True)
            ).order_by(Service.service_name).all()

            st.divider()

            st.subheader("Registrar nueva cita")

            if not customers:

                st.warning(
                    "Registra primero un cliente para este negocio."
                )

            elif not employees:

                st.warning(
                    "Este negocio no tiene empleados activos."
                )

            elif not services:

                st.warning(
                    "Este negocio no tiene servicios activos."
                )

            else:

                customer_options = {
                    f"{customer.full_name} (ID: {customer.id})":
                    customer.id
                    for customer in customers
                }

                employee_options = {
                    f"{employee.full_name} (ID: {employee.id})":
                    employee.id
                    for employee in employees
                }

                service_options = {
                    (
                        f"{service.service_name} - "
                        f"$ {service.price:,.0f} COP - "
                        f"{service.duration_minutes} minutos"
                    ): service.id
                    for service in services
                }

                with st.form("appointment_registration_form"):

                    selected_customer = st.selectbox(
                        "Cliente *",
                        list(customer_options.keys())
                    )

                    selected_service = st.selectbox(
                        "Servicio *",
                        list(service_options.keys())
                    )

                    selected_employee = st.selectbox(
                        "Empleado responsable *",
                        list(employee_options.keys())
                    )

                    col1, col2 = st.columns(2)

                    with col1:

                        appointment_date = st.date_input(
                            "Fecha de la cita *",
                            min_value=date.today()
                        )

                    with col2:

                        appointment_time = st.time_input(
                            "Hora de la cita *"
                        )

                    notes = st.text_area(
                        "Observaciones"
                    )

                    submitted = st.form_submit_button(
                        "Guardar cita",
                        use_container_width=True
                    )

                    if submitted:

                        scheduled_at = datetime.combine(
                            appointment_date,
                            appointment_time
                        )

                        if scheduled_at < datetime.now():

                            st.error(
                                "No puedes registrar una cita en una fecha u hora pasada."
                            )

                        else:

                            try:

                                appointment = create_appointment(
                                    db=db,
                                    business_id=business_id,
                                    customer_id=customer_options[selected_customer],
                                    service_id=service_options[selected_service],
                                    employee_id=employee_options[selected_employee],
                                    scheduled_at=scheduled_at,
                                    notes=notes.strip() or None
                                )

                                st.success(
                                    f"Cita registrada correctamente. "
                                    f"ID: {appointment.id}"
                                )

                                st.rerun()

                            except Exception as error:

                                db.rollback()

                                st.error(
                                    f"No fue posible registrar la cita: {error}"
                                )

            st.divider()

            st.subheader("Citas registradas")

            appointments = get_all_appointments(
                db,
                business_id
            )

            customer_names = {
                customer.id: customer.full_name
                for customer in customers
            }

            employee_names = {
                employee.id: employee.full_name
                for employee in db.query(Employee).filter(
                    Employee.business_id == business_id
                ).all()
            }

            service_names = {
                service.id: service.service_name
                for service in db.query(Service).filter(
                    Service.business_id == business_id
                ).all()
            }

            if appointments:

                st.write(
                    f"Total de citas: {len(appointments)}"
                )

                for appointment in appointments:

                    with st.container(border=True):

                        st.markdown(
                            f"### Cita #{appointment.id}"
                        )

                        col1, col2 = st.columns(2)

                        with col1:

                            st.write(
                                f"**Cliente:** "
                                f"{customer_names.get(appointment.customer_id, 'No disponible')}"
                            )

                            st.write(
                                f"**Servicio:** "
                                f"{service_names.get(appointment.service_id, 'No disponible')}"
                            )

                            st.write(
                                f"**Empleado:** "
                                f"{employee_names.get(appointment.employee_id, 'No disponible')}"
                            )

                        with col2:

                            st.write(
                                f"**Fecha:** "
                                f"{appointment.scheduled_at.strftime('%d/%m/%Y')}"
                            )

                            st.write(
                                f"**Hora:** "
                                f"{appointment.scheduled_at.strftime('%I:%M %p')}"
                            )

                            st.write(
                                f"**Precio:** "
                                f"$ {appointment.total_price:,.0f} COP"
                            )

                        st.write(
                            f"**Estado:** {appointment.status.upper()}"
                        )

                        st.write(
                            f"**Observaciones:** "
                            f"{appointment.notes or 'Sin observaciones'}"
                        )

                        if appointment.status != "cancelada":

                            allowed_statuses = [
                                "pendiente",
                                "confirmada",
                                "completada",
                                "cancelada"
                            ]

                            with st.form(
                                f"appointment_status_form_{appointment.id}"
                            ):

                                current_index = (
                                    allowed_statuses.index(
                                        appointment.status
                                    )
                                    if appointment.status in allowed_statuses
                                    else 0
                                )

                                new_status = st.selectbox(
                                    "Actualizar estado",
                                    allowed_statuses,
                                    index=current_index,
                                    key=f"appointment_status_{appointment.id}"
                                )

                                update_status = st.form_submit_button(
                                    "Guardar estado"
                                )

                                if update_status:

                                    try:

                                        update_appointment_status(
                                            db=db,
                                            appointment_id=appointment.id,
                                            business_id=business_id,
                                            new_status=new_status
                                        )

                                        st.success(
                                            "Estado actualizado correctamente."
                                        )

                                        st.rerun()

                                    except Exception as error:

                                        db.rollback()

                                        st.error(
                                            f"Error al actualizar estado: {error}"
                                        )

            else:

                st.info(
                    "Este negocio todavía no tiene citas registradas."
                )

    except Exception as error:

        st.error(
            f"Error en la gestion de citas: {error}"
        )

    finally:

        db.close()
        # ==================================================
# 12. GESTION DE INGRESOS
# ==================================================

elif menu == "Ingresos":

    st.header("Registro de ingresos")

    st.write(
        "Registra y consulta los ingresos "
        "generados por cada negocio."
    )

    db = SessionLocal()

    try:

        businesses = db.query(Business).filter(
            Business.is_active.is_(True)
        ).order_by(Business.business_name).all()

        if not businesses:

            st.warning(
                "Primero debes registrar un negocio."
            )

        else:

            business_options = {
                f"{business.business_name} (ID: {business.id})":
                business.id
                for business in businesses
            }

            selected_business = st.selectbox(
                "Selecciona el negocio",
                list(business_options.keys()),
                key="income_business"
            )

            business_id = business_options[selected_business]

            st.divider()

            st.subheader("Registrar nuevo ingreso")

            with st.form("income_registration_form"):

                amount = st.number_input(
                    "Valor del ingreso (COP) *",
                    min_value=0.0,
                    value=0.0,
                    step=5000.0
                )

                description = st.text_input(
                    "Descripcion del ingreso *",
                    placeholder="Ejemplo: Lavado premium"
                )

                category = st.text_input(
                    "Categoria",
                    placeholder="Ejemplo: Servicios"
                )

                income_date = st.date_input(
                    "Fecha del ingreso",
                    value=date.today()
                )

                submitted = st.form_submit_button(
                    "Guardar ingreso",
                    use_container_width=True
                )

                if submitted:

                    if amount <= 0:

                        st.error(
                            "El valor del ingreso debe ser mayor que cero."
                        )

                    elif not description.strip():

                        st.error(
                            "La descripcion del ingreso es obligatoria."
                        )

                    else:

                        try:

                            income = create_income(
                                db=db,
                                business_id=business_id,
                                amount=float(amount),
                                description=description.strip(),
                                category=category.strip() or None,
                                income_date=income_date
                            )

                            st.success(
                                f"Ingreso registrado correctamente. "
                                f"ID: {income.id}"
                            )

                            st.rerun()

                        except Exception as error:

                            db.rollback()

                            st.error(
                                f"No fue posible registrar el ingreso: {error}"
                            )

            st.divider()

            st.subheader("Resumen de ingresos")

            incomes = get_all_incomes(
                db,
                business_id
            )

            total_income = sum(
                float(income.amount or 0)
                for income in incomes
            )

            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "Total de ingresos",
                    f"$ {total_income:,.0f} COP"
                )

            with col2:

                st.metric(
                    "Cantidad de registros",
                    len(incomes)
                )

            st.divider()

            st.subheader("Ingresos registrados")

            if incomes:

                income_rows = []

                for income in incomes:

                    income_rows.append({
                        "ID": income.id,
                        "Fecha": (
                            income.income_date.strftime("%d/%m/%Y")
                            if income.income_date
                            else "Sin fecha"
                        ),
                        "Descripcion": income.description,
                        "Categoria": income.category or "Sin categoria",
                        "Valor (COP)": float(income.amount)
                    })

                st.dataframe(
                    income_rows,
                    use_container_width=True,
                    hide_index=True
                )

                st.divider()

                st.subheader("Eliminar ingreso")

                income_options = {
                    (
                        f"ID: {income.id} | "
                        f"{income.description} | "
                        f"$ {float(income.amount):,.0f} COP"
                    ): income.id
                    for income in incomes
                }

                selected_income = st.selectbox(
                    "Selecciona el ingreso que deseas eliminar",
                    list(income_options.keys()),
                    key="income_to_delete"
                )

                if st.button(
                    "Eliminar ingreso seleccionado",
                    use_container_width=True
                ):

                    try:

                        deleted = delete_income(
                            db=db,
                            income_id=income_options[selected_income],
                            business_id=business_id
                        )

                        if deleted:

                            st.success(
                                "El ingreso fue eliminado correctamente."
                            )

                            st.rerun()

                        else:

                            st.warning(
                                "No se encontro el ingreso seleccionado."
                            )

                    except Exception as error:

                        db.rollback()

                        st.error(
                            f"No fue posible eliminar el ingreso: {error}"
                        )

            else:

                st.info(
                    "Este negocio todavia no tiene ingresos registrados."
                )

    except Exception as error:

        st.error(
            f"Error en la gestion de ingresos: {error}"
        )

    finally:

        db.close()
        # ==================================================
# 13. MODULOS PENDIENTES DE INTEGRACION
# ==================================================

elif menu == "Egresos":

    st.header("Registro de egresos")

    st.write(
        "Registra y consulta los gastos "
        "generados por cada negocio."
    )

    db = SessionLocal()

    try:

        businesses = db.query(Business).filter(
            Business.is_active.is_(True)
        ).order_by(Business.business_name).all()

        if not businesses:

            st.warning(
                "Primero debes registrar un negocio."
            )

        else:

            business_options = {
                f"{business.business_name} (ID: {business.id})":
                business.id
                for business in businesses
            }

            selected_business = st.selectbox(
                "Selecciona el negocio",
                list(business_options.keys()),
                key="expense_business"
            )

            business_id = business_options[selected_business]

            st.divider()

            st.subheader("Registrar nuevo egreso")

            with st.form("expense_registration_form"):

                amount = st.number_input(
                    "Valor del egreso (COP) *",
                    min_value=0.0,
                    value=0.0,
                    step=5000.0
                )

                description = st.text_input(
                    "Descripcion del egreso *",
                    placeholder="Ejemplo: Compra de productos de limpieza"
                )

                category = st.selectbox(
                    "Categoria del egreso",
                    [
                        "Insumos y materiales",
                        "Nomina",
                        "Servicios publicos",
                        "Arriendo",
                        "Mantenimiento",
                        "Transporte",
                        "Publicidad",
                        "Impuestos",
                        "Otros"
                    ]
                )

                expense_date = st.date_input(
                    "Fecha del egreso",
                    value=date.today()
                )

                submitted = st.form_submit_button(
                    "Guardar egreso",
                    use_container_width=True
                )

                if submitted:

                    if amount <= 0:

                        st.error(
                            "El valor del egreso debe ser mayor que cero."
                        )

                    elif not description.strip():

                        st.error(
                            "La descripcion del egreso es obligatoria."
                        )

                    else:

                        try:

                            expense = create_expense(
                                db=db,
                                business_id=business_id,
                                amount=float(amount),
                                description=description.strip(),
                                category=category,
                                expense_date=expense_date
                            )

                            st.success(
                                f"Egreso registrado correctamente. "
                                f"ID: {expense.id}"
                            )

                            st.rerun()

                        except Exception as error:

                            db.rollback()

                            st.error(
                                f"No fue posible registrar el egreso: {error}"
                            )

            st.divider()

            st.subheader("Resumen de egresos")

            expenses = get_all_expenses(
                db,
                business_id
            )

            total_expenses = sum(
                float(expense.amount or 0)
                for expense in expenses
            )

            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "Total de egresos",
                    f"$ {total_expenses:,.0f} COP"
                )

            with col2:

                st.metric(
                    "Cantidad de registros",
                    len(expenses)
                )

            st.divider()

            st.subheader("Egresos registrados")

            if expenses:

                expense_rows = []

                for expense in expenses:

                    expense_rows.append({
                        "ID": expense.id,
                        "Fecha": (
                            expense.expense_date.strftime("%d/%m/%Y")
                            if expense.expense_date
                            else "Sin fecha"
                        ),
                        "Descripcion": expense.description,
                        "Categoria": expense.category or "Sin categoria",
                        "Valor (COP)": float(expense.amount)
                    })

                st.dataframe(
                    expense_rows,
                    use_container_width=True,
                    hide_index=True
                )

                st.divider()

                st.subheader("Eliminar egreso")

                expense_options = {
                    (
                        f"ID: {expense.id} | "
                        f"{expense.description} | "
                        f"$ {float(expense.amount):,.0f} COP"
                    ): expense.id
                    for expense in expenses
                }

                selected_expense = st.selectbox(
                    "Selecciona el egreso que deseas eliminar",
                    list(expense_options.keys()),
                    key="expense_to_delete"
                )

                if st.button(
                    "Eliminar egreso seleccionado",
                    use_container_width=True
                ):

                    try:

                        deleted = delete_expense(
                            db=db,
                            expense_id=expense_options[selected_expense],
                            business_id=business_id
                        )

                        if deleted:

                            st.success(
                                "El egreso fue eliminado correctamente."
                            )

                            st.rerun()

                        else:

                            st.warning(
                                "No se encontro el egreso seleccionado."
                            )

                    except Exception as error:

                        db.rollback()

                        st.error(
                            f"No fue posible eliminar el egreso: {error}"
                        )

            else:

                st.info(
                    "Este negocio todavia no tiene egresos registrados."
                )

    except Exception as error:

        st.error(
            f"Error en la gestion de egresos: {error}"
        )

    finally:

        db.close()

elif menu == "Analisis financiero":

    st.header("Analisis financiero")

    st.write(
        "Consulta el comportamiento financiero de tu negocio, "
        "analiza ingresos, egresos y rentabilidad."
    )

    db = SessionLocal()

    try:

        businesses = db.query(Business).filter(
            Business.is_active.is_(True)
        ).order_by(Business.business_name).all()

        if not businesses:

            st.warning(
                "Primero debes registrar un negocio."
            )

        else:

            business_options = {
                f"{business.business_name} (ID: {business.id})":
                business.id
                for business in businesses
            }

            selected_business = st.selectbox(
                "Selecciona el negocio",
                list(business_options.keys()),
                key="financial_analysis_business"
            )

            business_id = business_options[selected_business]

            business = db.query(Business).filter(
                Business.id == business_id
            ).first()

            currency = business.currency or "COP"

            st.caption(
                f"Moneda del negocio: {currency}"
            )

            st.divider()

            # FILTRO POR PERIODO

            st.subheader("Periodo de consulta")

            filter_by_date = st.checkbox(
                "Filtrar resultados por fechas",
                value=False,
                key="financial_date_filter"
            )

            start_date = None
            end_date = None
            valid_period = True

            if filter_by_date:

                col1, col2 = st.columns(2)

                with col1:

                    start_date = st.date_input(
                        "Fecha inicial",
                        value=date.today().replace(day=1),
                        key="financial_start_date"
                    )

                with col2:

                    end_date = st.date_input(
                        "Fecha final",
                        value=date.today(),
                        key="financial_end_date"
                    )

                if start_date > end_date:

                    st.error(
                        "La fecha inicial no puede ser posterior "
                        "a la fecha final."
                    )
                    valid_period = False

            else:

                st.info(
                    "Se están consultando todos los movimientos históricos."
                )

            if valid_period:

                # RESUMEN FINANCIERO

                summary = get_financial_summary(
                    db=db,
                    business_id=business_id,
                    start_date=start_date,
                    end_date=end_date
                )

                total_income = summary["total_income"]
                total_expenses = summary["total_expenses"]
                balance = summary["balance"]
                profit_margin = summary["profit_margin"]

                st.divider()

                st.subheader("Resumen financiero")

                col1, col2 = st.columns(2)

                with col1:

                    st.metric(
                        "Total de ingresos",
                        f"$ {total_income:,.0f} {currency}"
                    )

                with col2:

                    st.metric(
                        "Total de egresos",
                        f"$ {total_expenses:,.0f} {currency}"
                    )

                col3, col4 = st.columns(2)

                with col3:

                    st.metric(
                        "Balance",
                        f"$ {balance:,.0f} {currency}"
                    )

                with col4:

                    st.metric(
                        "Margen de utilidad",
                        f"{profit_margin:.2f}%"
                    )

                if balance > 0:

                    st.success(
                        "El negocio presenta un balance positivo."
                    )

                elif balance < 0:

                    st.warning(
                        "Los egresos superan los ingresos durante "
                        "el periodo consultado."
                    )

                else:

                    st.info(
                        "Los ingresos y egresos están equilibrados."
                    )

                # COMPARACION DE INGRESOS Y EGRESOS

                st.divider()

                st.subheader("Comparación de ingresos y egresos")

                comparison_data = {
                    "Concepto": ["Ingresos", "Egresos"],
                    "Valor": [
                        float(total_income or 0),
                        float(total_expenses or 0)
                    ]
                }

                fig_comparison = px.bar(
                    comparison_data,
                    x="Concepto",
                    y="Valor",
                    title="Ingresos frente a egresos",
                    text="Valor"
                )

                fig_comparison.update_layout(
                    yaxis_title=f"Valor ({currency})",
                    xaxis_title="",
                    showlegend=False
                )

                fig_comparison.update_traces(
                    texttemplate="$ %{y:,.0f}",
                    textposition="outside"
                )

                st.plotly_chart(
                    fig_comparison,
                    use_container_width=True
                )

                # INGRESOS POR CATEGORIA

                st.divider()

                st.subheader("Ingresos por categoría")

                income_categories = get_income_by_category(
                    db=db,
                    business_id=business_id,
                    start_date=start_date,
                    end_date=end_date
                )

                if income_categories:

                    income_names = [
                        category or "Sin categoría"
                        for category, total in income_categories
                    ]

                    income_values = [
                        float(total or 0)
                        for category, total in income_categories
                    ]

                    fig_income = px.pie(
                        names=income_names,
                        values=income_values,
                        title="Distribución de ingresos",
                        hole=0.35
                    )

                    fig_income.update_traces(
                        textposition="inside",
                        textinfo="percent+label"
                    )

                    st.plotly_chart(
                        fig_income,
                        use_container_width=True
                    )

                    st.dataframe(
                        [
                            {
                                "Categoría": category or "Sin categoría",
                                f"Total ({currency})": float(total or 0)
                            }
                            for category, total in income_categories
                        ],
                        use_container_width=True,
                        hide_index=True
                    )

                else:

                    st.info(
                        "No hay ingresos por categoría en este periodo."
                    )

                # EGRESOS POR CATEGORIA

                st.divider()

                st.subheader("Egresos por categoría")

                expense_categories = get_expenses_by_category(
                    db=db,
                    business_id=business_id,
                    start_date=start_date,
                    end_date=end_date
                )

                if expense_categories:

                    expense_names = [
                        category or "Sin categoría"
                        for category, total in expense_categories
                    ]

                    expense_values = [
                        float(total or 0)
                        for category, total in expense_categories
                    ]

                    fig_expenses = px.pie(
                        names=expense_names,
                        values=expense_values,
                        title="Distribución de egresos",
                        hole=0.35
                    )

                    fig_expenses.update_traces(
                        textposition="inside",
                        textinfo="percent+label"
                    )

                    st.plotly_chart(
                        fig_expenses,
                        use_container_width=True
                    )

                    st.dataframe(
                        [
                            {
                                "Categoría": category or "Sin categoría",
                                f"Total ({currency})": float(total or 0)
                            }
                            for category, total in expense_categories
                        ],
                        use_container_width=True,
                        hide_index=True
                    )

                else:

                    st.info(
                        "No hay egresos por categoría en este periodo."
                    )

                st.divider()

                st.caption(
                    "SMARTBIZ AI | Análisis financiero basado "
                    "en los movimientos registrados."
                )

    except Exception as error:

        st.error(
            f"No fue posible generar el análisis financiero: {error}"
        )

    finally:

        db.close()

elif menu == "Inteligencia artificial":

    st.header("Inteligencia artificial")
    st.write(
        "Analiza los indicadores financieros del negocio mediante "
        "reglas financieras y el modelo de Machine Learning entrenado."
    )

    db = SessionLocal()

    try:
        businesses = db.query(Business).filter(
            Business.is_active.is_(True)
        ).order_by(Business.business_name).all()

        if not businesses:
            st.warning("Primero debes registrar un negocio activo.")
        else:
            business_options = {
                f"{business.business_name} (ID: {business.id})": business.id
                for business in businesses
            }
            selected_business = st.selectbox(
                "Selecciona el negocio",
                list(business_options.keys()),
                key="ai_business"
            )
            business_id = business_options[selected_business]
            business = next(item for item in businesses if item.id == business_id)
            currency = business.currency or "COP"

            st.divider()
            st.subheader("Análisis de riesgo financiero")

            financial_summary = get_financial_summary(
                db=db,
                business_id=business_id
            )

            total_income = float(financial_summary["total_income"] or 0)
            total_expenses = float(financial_summary["total_expenses"] or 0)
            balance = float(financial_summary["balance"] or 0)
            profit_margin = float(financial_summary["profit_margin"] or 0)

            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Ingresos", f"$ {total_income:,.0f} {currency}")
            col2.metric("Egresos", f"$ {total_expenses:,.0f} {currency}")
            col3.metric("Balance", f"$ {balance:,.0f} {currency}")
            col4.metric("Margen", f"{profit_margin:.2f}%")

            rule_result = evaluate_financial_risk({
                "total_income": total_income,
                "total_expenses": total_expenses,
                "balance": balance,
                "profit_margin": profit_margin
            })

            prediction_data = {
                "total_income": total_income,
                "total_expenses": total_expenses,
                "balance": balance,
                "profit_margin": profit_margin,
                "expense_ratio": float(rule_result["expense_ratio"])
            }
            prediction = predict_financial_risk(prediction_data)
            predicted_level = prediction["predicted_risk"]
            confidence = prediction["confidence"]

            st.divider()
            st.subheader("Resultado del modelo de Machine Learning")
            result_col1, result_col2, result_col3 = st.columns(3)
            result_col1.metric("Riesgo estimado", predicted_level.upper())
            result_col2.metric("Confianza estimada", f"{confidence:.2f}%")
            result_col3.metric("Puntaje de reglas", rule_result["risk_score"])
            st.caption(
                f"Clasificación por reglas: {rule_result['risk_level'].upper()} | "
                f"Clasificación del modelo: {predicted_level.upper()}"
            )

            probabilities = prediction.get("class_probabilities", {})
            if probabilities:
                st.subheader("Probabilidades por nivel de riesgo")
                st.dataframe(
                    [
                        {"Nivel de riesgo": level.capitalize(), "Probabilidad (%)": value}
                        for level, value in probabilities.items()
                    ],
                    use_container_width=True,
                    hide_index=True
                )

            st.subheader("Observaciones financieras")
            observations = rule_result.get("observations", [])
            if observations:
                for observation in observations:
                    st.write(f"- {observation}")
            else:
                st.success("Las reglas financieras no identifican observaciones adicionales.")

            # RECOMENDACIONES
            st.subheader("Recomendaciones")

            recommendations_result = generate_financial_recommendations(
                rule_result
            )

            recommendation_items = recommendations_result.get(
                "recommendations", []
            ) if isinstance(recommendations_result, dict) else recommendations_result

            if recommendation_items:
                for recommendation in recommendation_items:
                    st.write(f"- {recommendation}")
            else:
                st.info("No hay recomendaciones disponibles.")

            st.info(
                "Modelo experimental entrenado con escenarios sintéticos. "
                "Sus resultados son orientativos y no constituyen una predicción "
                "validada sobre resultados financieros futuros."
            )

            st.divider()

            if st.button(
                "Generar alerta automática",
                type="primary",
                use_container_width=True,
                key="generate_ai_financial_alert"
            ):
                try:
                    with st.spinner("Analizando y generando alerta..."):
                        alert_result = generate_automatic_financial_alert(
                            db=db,
                            business_id=business_id,
                            financial_summary={
                                "total_income": total_income,
                                "total_expenses": total_expenses,
                                "balance": balance,
                                "profit_margin": profit_margin
                            }
                        )

                    if alert_result.get("alert_created"):
                        st.success(
                            f"Alerta registrada correctamente. "
                            f"ID: {alert_result.get('alert_id')}"
                        )
                    else:
                        st.info(
                            alert_result.get(
                                "reason",
                                "No se requiere generar una alerta financiera."
                            )
                        )

                except Exception as error:
                    db.rollback()
                    st.error(
                        f"No fue posible generar la alerta: {error}"
                    )

    except Exception as error:
        st.error(f"No fue posible ejecutar el análisis de IA: {error}")
    finally:
        db.close()

elif menu == "Alertas financieras":

    st.header("Alertas financieras")
    st.write(
        "Consulta, filtra y gestiona las alertas generadas "
        "por el análisis financiero y el modelo de inteligencia artificial."
    )

    db = SessionLocal()

    try:
        businesses = db.query(Business).filter(
            Business.is_active.is_(True)
        ).order_by(Business.business_name).all()

        if not businesses:
            st.warning("Primero debes registrar un negocio activo.")
        else:
            business_options = {
                f"{business.business_name} (ID: {business.id})": business.id
                for business in businesses
            }
            selected_business = st.selectbox(
                "Selecciona el negocio",
                list(business_options.keys()),
                key="alerts_business"
            )
            business_id = business_options[selected_business]

            alerts = db.query(FinancialAlert).filter(
                FinancialAlert.business_id == business_id
            ).order_by(FinancialAlert.detected_at.desc()).all()

            pending_alerts = [
                alert for alert in alerts
                if str(alert.status).lower() in ("pendiente", "pending")
            ]
            resolved_alerts = [
                alert for alert in alerts
                if str(alert.status).lower() in ("resuelta", "resolved")
            ]
            critical_alerts = [
                alert for alert in alerts
                if str(alert.severity).lower() in ("critica", "critical")
            ]

            st.divider()
            metric1, metric2, metric3, metric4 = st.columns(4)
            metric1.metric("Total", len(alerts))
            metric2.metric("Pendientes", len(pending_alerts))
            metric3.metric("Resueltas", len(resolved_alerts))
            metric4.metric("Críticas", len(critical_alerts))

            st.divider()
            status_filter = st.selectbox(
                "Filtrar por estado",
                ["Todas", "Pendientes", "Resueltas"],
                key="alert_status_filter"
            )
            if status_filter == "Pendientes":
                visible_alerts = pending_alerts
            elif status_filter == "Resueltas":
                visible_alerts = resolved_alerts
            else:
                visible_alerts = alerts

            if not visible_alerts:
                st.info("No hay alertas para el filtro seleccionado.")
            else:
                for alert in visible_alerts:
                    with st.container(border=True):
                        severity_label = str(alert.severity or "sin definir").upper()
                        status_label = str(alert.status or "sin definir").upper()
                        detected_label = (
                            alert.detected_at.strftime("%d/%m/%Y %H:%M")
                            if alert.detected_at else "Fecha no disponible"
                        )
                        st.markdown(f"### {alert.title}")
                        info_col1, info_col2, info_col3 = st.columns(3)
                        info_col1.write(f"**Gravedad:** {severity_label}")
                        info_col2.write(f"**Estado:** {status_label}")
                        info_col3.write(f"**Detectada:** {detected_label}")
                        st.write(alert.description)

                        extra_data = alert.extra_data or {}
                        if extra_data:
                            with st.expander("Detalles del análisis"):
                                st.json(extra_data)

                        if str(alert.status).lower() in ("pendiente", "pending"):
                            if st.button(
                                "Marcar como resuelta",
                                key=f"resolve_alert_{alert.id}",
                                use_container_width=True
                            ):
                                try:
                                    alert.status = "resuelta"
                                    alert.resolved_at = datetime.now(timezone.utc)
                                    db.commit()
                                    st.success("La alerta fue marcada como resuelta.")
                                    st.rerun()
                                except Exception as error:
                                    db.rollback()
                                    st.error(f"No fue posible actualizar la alerta: {error}")

    except Exception as error:
        st.error(f"No fue posible cargar las alertas financieras: {error}")
    finally:
        db.close()


# ==================================================
# 14. PIE DE PAGINA
# ==================================================

st.sidebar.divider()

st.sidebar.caption(
    f"SMARTBIZ AI v{APP_VERSION}"
)

st.sidebar.caption(
    "Plataforma inteligente de gestion empresarial"
)