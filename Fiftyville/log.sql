-- log.sql - Investigação do roubo do CS50 Duck em Fiftyville
-- Data: 28 de julho de 2024, Local: Rua Humphrey

-- PASSO 1: Encontrar o relatório da cena do crime
-- Procurando pelo relatório do crime na data e local específicos
SELECT description FROM crime_scene_reports
WHERE year = 2024 AND month = 7 AND day = 28
AND street = 'Humphrey Street';

-- O relatório indica: "O roubo ocorreu às 10h15. Três testemunhas foram entrevistadas.
-- Cada testemunha mencionou a padaria."

-- PASSO 2: Verificar entrevistas das testemunhas
SELECT name, transcript FROM interviews
WHERE year = 2024 AND month = 7 AND day = 28
AND transcript LIKE '%bakery%';

-- Testemunhas: Ruth, Eugene, Raymond
-- Ruth: "Vi o ladrão sair da padaria entre 10h15 e 10h25. Dirigiu-se ao estacionamento."
-- Eugene: "Vi o ladrão no caixa eletrônico na Rua Leggett mais cedo, de manhã."
-- Raymond: "Ouvi o ladrão dizer que planejava pegar o primeiro voo de Fiftyville amanhã (29/07).
--           Pediu ao cúmplice para comprar a passagem."

-- PASSO 3: Verificar câmeras de segurança da padaria (bakery_security_logs)
SELECT license_plate, hour, minute FROM bakery_security_logs
WHERE year = 2024 AND month = 7 AND day = 28
AND hour = 10 AND minute BETWEEN 15 AND 25
AND activity = 'exit';

-- PASSO 4: Verificar transações ATM na Rua Leggett pela manhã
SELECT account_number, amount FROM atm_transactions
WHERE year = 2024 AND month = 7 AND day = 28
AND atm_location = 'Leggett Street' AND transaction_type = 'withdraw';

-- PASSO 5: Ligar contas bancárias às pessoas
SELECT people.name, people.phone_number, people.license_plate
FROM people
JOIN bank_accounts ON people.id = bank_accounts.person_id
JOIN atm_transactions ON bank_accounts.account_number = atm_transactions.account_number
WHERE atm_transactions.year = 2024 AND atm_transactions.month = 7 AND atm_transactions.day = 28
AND atm_transactions.atm_location = 'Leggett Street'
AND atm_transactions.transaction_type = 'withdraw';

-- PASSO 6: Cruzar com as placas de carro que saíram da padaria
SELECT people.name FROM people
WHERE people.license_plate IN (
    SELECT license_plate FROM bakery_security_logs
    WHERE year = 2024 AND month = 7 AND day = 28
    AND hour = 10 AND minute BETWEEN 15 AND 25
    AND activity = 'exit'
)
AND people.name IN (
    SELECT people.name FROM people
    JOIN bank_accounts ON people.id = bank_accounts.person_id
    JOIN atm_transactions ON bank_accounts.account_number = atm_transactions.account_number
    WHERE atm_transactions.year = 2024 AND atm_transactions.month = 7 AND atm_transactions.day = 28
    AND atm_transactions.atm_location = 'Leggett Street'
    AND atm_transactions.transaction_type = 'withdraw'
);

-- Suspeitos: Bruce, Diana, Iman, Luca

-- PASSO 7: Verificar chamadas telefônicas (Raymond disse que o ladrão ligou)
-- Chamadas com menos de 1 minuto no dia do roubo
SELECT caller, receiver, duration FROM phone_calls
WHERE year = 2024 AND month = 7 AND day = 28
AND duration < 60;

-- PASSO 8: Cruzar suspeitos com chamadas
SELECT people.name FROM people
WHERE people.phone_number IN (
    SELECT caller FROM phone_calls
    WHERE year = 2024 AND month = 7 AND day = 28
    AND duration < 60
)
AND people.name IN ('Bruce', 'Diana', 'Iman', 'Luca');

-- Suspeitos restantes: Bruce, Diana

-- PASSO 9: Verificar o primeiro voo de 29 de julho de Fiftyville
-- Encontrar o aeroporto de Fiftyville
SELECT id, abbreviation, full_name FROM airports
WHERE city = 'Fiftyville';

-- ID do aeroporto de Fiftyville: 8 (CSF)

-- Encontrar o primeiro voo de 29 de julho
SELECT flights.id, destination_airport_id, hour, minute FROM flights
WHERE origin_airport_id = 8
AND year = 2024 AND month = 7 AND day = 29
ORDER BY hour, minute LIMIT 1;

-- Primeiro voo: ID 36, destino: aeroporto 4 (LGA - LaGuardia Airport, NYC), às 8h20

-- PASSO 10: Verificar passageiros no voo 36
SELECT people.name FROM people
JOIN passengers ON people.passport_number = passengers.passport_number
WHERE passengers.flight_id = 36
AND people.name IN ('Bruce', 'Diana');

-- Bruce está no voo 36

-- PASSO 11: Identificar o cúmplice (quem recebeu a ligação de Bruce)
-- Bruce chamou alguém por menos de 1 minuto no dia do roubo
SELECT p2.name AS accomplice
FROM phone_calls
JOIN people AS p1 ON phone_calls.caller = p1.phone_number
JOIN people AS p2 ON phone_calls.receiver = p2.phone_number
WHERE p1.name = 'Bruce'
AND phone_calls.year = 2024 AND phone_calls.month = 7 AND phone_calls.day = 28
AND phone_calls.duration < 60;

-- Cúmplice: Robin

-- PASSO 12: Verificar cidade de destino
SELECT city FROM airports WHERE id = 4;

-- Cidade de destino: New York City
