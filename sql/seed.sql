-- Demo Seed Data (seed.sql)

PRAGMA foreign_keys = ON;

INSERT INTO customers (customer_id, full_name, phone, email, created_at) VALUES
(1, 'Ayse Demir',    '0532-111-2233', 'ayse.demir@example.com',    '2026-12-01T09:00:00Z'),
(2, 'Burak Sahin',   '0533-222-3344', 'burak.sahin@example.com',   '2026-12-02T10:15:00Z'),
(3, 'Ceren Yildiz',  '0534-333-4455', 'ceren.yildiz@example.com',  '2026-12-03T11:30:00Z'),
(4, 'Deniz Arslan',  '0535-444-5566', 'deniz.arslan@example.com',  '2026-12-04T14:00:00Z');

INSERT INTO devices (device_id, customer_id, device_type, brand, model, serial_number, created_at) VALUES
(1, 1, 'Laptop',     'Lenovo',  'ThinkPad X1',    'SN-LNV-1001', '2026-12-01T09:05:00Z'),
(2, 1, 'Smartphone', 'Apple',   'iPhone 14',      'SN-APL-2002', '2026-12-05T13:20:00Z'),
(3, 2, 'Tablet',     'Samsung', 'Galaxy Tab S9',  'SN-SMS-3003', '2026-12-02T10:20:00Z'),
(4, 3, 'Laptop',     'Apple',   'MacBook Air M2', 'SN-APL-4004', '2026-12-03T11:35:00Z'),
(5, 4, 'Console',    'Sony',    'PlayStation 5',  'SN-SNY-5005', '2026-12-04T14:05:00Z');

INSERT INTO technicians (technician_id, full_name, specialty, phone, is_active) VALUES
(1, 'Ahmet Yilmaz', 'Laptop & Motherboard Repair', '0541-100-0001', 1),
(2, 'Zeynep Kaya',  'Mobile & Display Repair',     '0542-200-0002', 1),
(3, 'Mehmet Oz',    'Console & Power Supply',      '0543-300-0003', 1);

INSERT INTO service_requests (request_id, customer_id, device_id, technician_id, issue_description, priority, status, created_at, updated_at, delivered_at) VALUES
(1, 1, 2, NULL, 'Charging port has loose contact, device does not charge.',       'MEDIUM', 'OPEN',             '2026-12-08T09:30:00Z', '2026-12-08T09:30:00Z', NULL),
(2, 1, 1, 1,    'Laptop fails to power on, power LED blinks.',                    'HIGH',   'ASSIGNED',         '2026-12-07T10:00:00Z', '2026-12-07T11:00:00Z', NULL),
(3, 3, 4, 1,    'Several keyboard keys unresponsive and fan runs loud.',          'MEDIUM', 'QUOTED',           '2026-12-06T12:00:00Z', '2026-12-07T15:00:00Z', NULL),
(4, 4, 5, 1,    'No HDMI video output, port pins appear damaged.',                'URGENT', 'IN_REPAIR',        '2026-12-05T14:30:00Z', '2026-12-07T16:00:00Z', NULL),
(5, 2, 3, 2,    'Top-right corner of touchscreen is unresponsive.',               'HIGH',   'QUOTED',           '2026-12-07T09:15:00Z', '2026-12-08T10:45:00Z', NULL),
(6, 1, 1, 1,    'SSD upgrade and thermal paste maintenance.',                     'LOW',    'DELIVERED',        '2026-11-20T09:00:00Z', '2026-11-24T17:00:00Z', '2026-11-24T17:00:00Z'),
(7, 2, 3, 2,    'Battery drains rapidly.',                                        'LOW',    'CLOSED_REJECTED',  '2026-12-01T11:00:00Z', '2026-12-02T16:30:00Z', NULL),
(8, 3, 4, 2,    'Screen hinge repaired, waiting for customer pickup.',            'MEDIUM', 'REPAIR_COMPLETED', '2026-12-04T10:00:00Z', '2026-12-08T14:00:00Z', NULL);

INSERT INTO service_quotes (quote_id, request_id, technician_id, inspection_notes, estimated_cost, status, created_at, decided_at) VALUES
(1, 3, 1, 'Keyboard module replacement and fan cleaning required.', 4250.00, 'PENDING_APPROVAL', '2026-12-07T15:00:00Z', NULL),
(2, 5, 2, 'Original touchscreen digitizer replacement required.',   3600.00, 'PENDING_APPROVAL', '2026-12-08T10:45:00Z', NULL),
(3, 4, 1, 'HDMI port resoldering and socket replacement.',          2800.00, 'APPROVED',         '2026-12-06T11:00:00Z', '2026-12-06T18:20:00Z'),
(4, 6, 1, '1TB NVMe SSD and thermal maintenance package.',          3100.00, 'APPROVED',         '2026-11-21T10:00:00Z', '2026-11-21T13:00:00Z'),
(5, 7, 2, 'Original battery replacement.',                          2400.00, 'REJECTED',         '2026-12-01T15:00:00Z', '2026-12-02T16:30:00Z');
