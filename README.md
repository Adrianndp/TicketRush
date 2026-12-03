# TicketRush

React ──► Django API ──► Redis      (seat holds, waiting room, cache, rate limit)
              │
              └──publish──► RabbitMQ
                              ├─ payment.requested ──► payment-service (fake PSP)
                              ├─ booking.confirmed ──► ticket-service (generate PDF)
                              └─ booking.confirmed ──► email-service