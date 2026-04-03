document.addEventListener('DOMContentLoaded', function () {
    const calendarEl = document.getElementById('calendar');

    const calendar = new FullCalendar.Calendar(calendarEl, {
        initialView: 'dayGridMonth',
        headerToolbar: {
            left: 'prev,next today',
            center: 'title',
            right: 'dayGridMonth,listMonth'
        },
        events: '/api/sessions',
        eventClick: function(info) {
            info.jsEvent.preventDefault();
            if (info.event.url) {
                window.location.href = info.event.url;
            }
        },
        eventDidMount: function(info) {
            const status = info.event.extendedProps.status;
            const labels = {
                upcoming: 'Upcoming session',
                complete: 'Session complete – doc available',
                pending:  'Past session – doc pending'
            };
            info.el.title = labels[status] || '';
        },
        height: 'auto',
        buttonText: {
            today: 'Today',
            month: 'Month',
            list:  'List'
        }
    });

    calendar.render();
});