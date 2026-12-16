-- Required SQL Queries (queries.sql)

-- Query 1 (FR-07): Open service requests assigned to a selected technician (technician_id = 1)
SELECT
    sr.request_id,
    t.full_name AS technician_name,
    c.full_name AS customer_name,
    d.device_type || ' - ' || d.brand || ' ' || d.model AS device_info,
    sr.priority,
    sr.status,
    sr.created_at
FROM service_requests sr
JOIN technicians t ON t.technician_id = sr.technician_id
JOIN customers   c ON c.customer_id   = sr.customer_id
JOIN devices     d ON d.device_id     = sr.device_id
WHERE sr.technician_id = 1
  AND sr.status IN ('OPEN', 'ASSIGNED', 'QUOTED', 'IN_REPAIR', 'REPAIR_COMPLETED')
ORDER BY sr.created_at DESC;

-- Query 2 (FR-08): Price quotes awaiting customer decision
SELECT
    sq.quote_id,
    sq.request_id,
    c.full_name AS customer_name,
    d.brand || ' ' || d.model AS device_model,
    t.full_name AS technician_name,
    sq.estimated_cost,
    sq.status AS quote_status,
    sr.status AS request_status,
    sq.created_at AS quoted_at
FROM service_quotes sq
JOIN service_requests sr ON sr.request_id   = sq.request_id
JOIN customers        c  ON c.customer_id   = sr.customer_id
JOIN devices          d  ON d.device_id     = sr.device_id
JOIN technicians      t  ON t.technician_id = sq.technician_id
WHERE sq.status = 'PENDING_APPROVAL'
ORDER BY sq.created_at ASC;
