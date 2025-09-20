-- SQL Script to insert CCAM codes for dental procedures
-- Execute this in pgAdmin or any PostgreSQL client

-- Insert CCAM codes into treatments_ccam_code table
INSERT INTO treatments_ccam_code (
    id,
    code,
    description,
    category,
    subcategory,
    base_price,
    insurance_coverage,
    duration_minutes,
    complexity_level,
    is_active,
    created_at,
    updated_at
) VALUES 
-- Preventive and Diagnostic Procedures
(gen_random_uuid(), 'HBMD001', 'Examen clinique complet', 'Diagnostic', 'Examen', 25.00, 100.00, 15, 'LOW', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD002', 'Examen radiologique panoramique', 'Diagnostic', 'Radiologie', 45.00, 100.00, 10, 'LOW', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD003', 'Radiographie rétro-alvéolaire', 'Diagnostic', 'Radiologie', 12.00, 100.00, 5, 'LOW', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD004', 'Détartrage complet', 'Préventif', 'Hygiène', 35.00, 100.00, 30, 'LOW', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD005', 'Surfaçage radiculaire par quadrant', 'Préventif', 'Parodontologie', 80.00, 100.00, 45, 'MEDIUM', true, NOW(), NOW()),

-- Conservative Dentistry (Fillings)
(gen_random_uuid(), 'HBMD006', 'Obturation composite 1 face', 'Conservateur', 'Obturation', 45.00, 100.00, 30, 'LOW', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD007', 'Obturation composite 2 faces', 'Conservateur', 'Obturation', 65.00, 100.00, 45, 'MEDIUM', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD008', 'Obturation composite 3 faces', 'Conservateur', 'Obturation', 85.00, 100.00, 60, 'MEDIUM', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD009', 'Obturation amalgame 1 face', 'Conservateur', 'Obturation', 35.00, 100.00, 25, 'LOW', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD010', 'Obturation amalgame 2 faces', 'Conservateur', 'Obturation', 50.00, 100.00, 35, 'LOW', true, NOW(), NOW()),

-- Endodontics (Root Canal Treatment)
(gen_random_uuid(), 'HBMD011', 'Traitement endodontique monoradiculé', 'Endodontie', 'Traitement', 120.00, 100.00, 90, 'HIGH', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD012', 'Traitement endodontique biradiculé', 'Endodontie', 'Traitement', 180.00, 100.00, 120, 'HIGH', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD013', 'Traitement endodontique multiradiculé', 'Endodontie', 'Traitement', 250.00, 100.00, 150, 'VERY_HIGH', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD014', 'Reconstitution endodontique', 'Endodontie', 'Reconstitution', 80.00, 100.00, 45, 'MEDIUM', true, NOW(), NOW()),

-- Prosthetics (Crowns and Bridges)
(gen_random_uuid(), 'HBMD015', 'Couronne métallique', 'Prothèse', 'Couronne', 200.00, 100.00, 60, 'MEDIUM', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD016', 'Couronne céramo-métallique', 'Prothèse', 'Couronne', 350.00, 100.00, 90, 'HIGH', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD017', 'Couronne céramique', 'Prothèse', 'Couronne', 450.00, 100.00, 120, 'HIGH', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD018', 'Bridge 3 éléments', 'Prothèse', 'Bridge', 800.00, 100.00, 180, 'VERY_HIGH', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD019', 'Bridge 4 éléments', 'Prothèse', 'Bridge', 1000.00, 100.00, 240, 'VERY_HIGH', true, NOW(), NOW()),

-- Oral Surgery
(gen_random_uuid(), 'HBMD020', 'Extraction dentaire simple', 'Chirurgie', 'Extraction', 45.00, 100.00, 20, 'LOW', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD021', 'Extraction dentaire chirurgicale', 'Chirurgie', 'Extraction', 120.00, 100.00, 60, 'HIGH', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD022', 'Extraction dent de sagesse', 'Chirurgie', 'Extraction', 150.00, 100.00, 90, 'HIGH', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD023', 'Pose implant dentaire', 'Chirurgie', 'Implant', 800.00, 100.00, 120, 'VERY_HIGH', true, NOW(), NOW()),

-- Periodontics
(gen_random_uuid(), 'HBMD024', 'Greffe gingivale', 'Parodontologie', 'Chirurgie', 300.00, 100.00, 90, 'HIGH', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD025', 'Régénération tissulaire guidée', 'Parodontologie', 'Chirurgie', 500.00, 100.00, 120, 'VERY_HIGH', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD026', 'Lambeau d''assainissement', 'Parodontologie', 'Chirurgie', 200.00, 100.00, 60, 'MEDIUM', true, NOW(), NOW()),

-- Orthodontics
(gen_random_uuid(), 'HBMD027', 'Appareil orthodontique fixe', 'Orthodontie', 'Appareillage', 1500.00, 100.00, 120, 'VERY_HIGH', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD028', 'Appareil orthodontique amovible', 'Orthodontie', 'Appareillage', 800.00, 100.00, 60, 'HIGH', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD029', 'Contention orthodontique', 'Orthodontie', 'Contention', 200.00, 100.00, 30, 'MEDIUM', true, NOW(), NOW()),

-- Pediatric Dentistry
(gen_random_uuid(), 'HBMD030', 'Obturation pédiatrique', 'Pédodontie', 'Obturation', 35.00, 100.00, 25, 'LOW', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD031', 'Pulpotomie', 'Pédodontie', 'Endodontie', 80.00, 100.00, 45, 'MEDIUM', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD032', 'Couronne pédiatrique', 'Pédodontie', 'Prothèse', 120.00, 100.00, 60, 'MEDIUM', true, NOW(), NOW()),

-- Emergency Procedures
(gen_random_uuid(), 'HBMD033', 'Consultation d''urgence', 'Urgence', 'Consultation', 30.00, 100.00, 15, 'LOW', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD034', 'Drainage abcès', 'Urgence', 'Chirurgie', 80.00, 100.00, 30, 'MEDIUM', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD035', 'Suture plaie buccale', 'Urgence', 'Chirurgie', 60.00, 100.00, 20, 'LOW', true, NOW(), NOW()),

-- Preventive Procedures
(gen_random_uuid(), 'HBMD036', 'Application vernis fluoré', 'Préventif', 'Fluor', 15.00, 100.00, 10, 'LOW', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD037', 'Scellement de sillons', 'Préventif', 'Scellement', 25.00, 100.00, 20, 'LOW', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD038', 'Bite-wing radiographie', 'Diagnostic', 'Radiologie', 8.00, 100.00, 5, 'LOW', true, NOW(), NOW()),

-- Prosthetic Maintenance
(gen_random_uuid(), 'HBMD039', 'Réparation prothèse amovible', 'Prothèse', 'Réparation', 80.00, 100.00, 45, 'MEDIUM', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD040', 'Rebasage prothèse', 'Prothèse', 'Rebasage', 120.00, 100.00, 60, 'MEDIUM', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD041', 'Réparation couronne', 'Prothèse', 'Réparation', 100.00, 100.00, 45, 'MEDIUM', true, NOW(), NOW()),

-- Additional Common Procedures
(gen_random_uuid(), 'HBMD042', 'Blanchiment dentaire', 'Esthétique', 'Blanchiment', 200.00, 100.00, 90, 'MEDIUM', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD043', 'Facette céramique', 'Esthétique', 'Facette', 400.00, 100.00, 120, 'HIGH', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD044', 'Inlay/Onlay céramique', 'Conservateur', 'Inlay', 300.00, 100.00, 90, 'HIGH', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD045', 'Inlay/Onlay composite', 'Conservateur', 'Inlay', 200.00, 100.00, 75, 'MEDIUM', true, NOW(), NOW()),

-- Specialized Procedures
(gen_random_uuid(), 'HBMD046', 'Biopsie buccale', 'Pathologie', 'Biopsie', 150.00, 100.00, 30, 'MEDIUM', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD047', 'Exérèse lésion', 'Pathologie', 'Chirurgie', 200.00, 100.00, 45, 'HIGH', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD048', 'Greffe osseuse', 'Chirurgie', 'Greffe', 600.00, 100.00, 120, 'VERY_HIGH', true, NOW(), NOW()),

-- Maintenance and Follow-up
(gen_random_uuid(), 'HBMD049', 'Contrôle post-opératoire', 'Suivi', 'Contrôle', 20.00, 100.00, 10, 'LOW', true, NOW(), NOW()),
(gen_random_uuid(), 'HBMD050', 'Révision prothèse', 'Prothèse', 'Révision', 60.00, 100.00, 30, 'LOW', true, NOW(), NOW());

-- Verify the insertions
SELECT 
    code,
    description,
    category,
    base_price,
    duration_minutes,
    complexity_level
FROM treatments_ccam_code 
ORDER BY category, code;
