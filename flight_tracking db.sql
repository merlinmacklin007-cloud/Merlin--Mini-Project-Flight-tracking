select*from aircrafts_info;
select*from airports_info;
select*from flights;
select*from airport_delays;

#1. Total number of flights for each aircraft model
SELECT 
    a.model,
    COUNT(f.flight_id) AS total_flights
FROM flights f
JOIN aircrafts_info a
    ON f.aircraft_registration = a.registration
GROUP BY a.model
ORDER BY total_flights DESC;

#2. Average delay time for each airport

SELECT 
    a.registration,
    a.model,
    COUNT(f.flight_id) AS flight_count
FROM aircrafts_info a
JOIN flights f
    ON a.registration = f.aircraft_registration
GROUP BY a.registration, a.model
HAVING COUNT(f.flight_id) > 5
ORDER BY flight_count DESC;

# 3.Airports with more than 5 outbound flights
SELECT 
    ap.airport_name,
    COUNT(f.flight_id) AS outbound_flights
FROM airports_info ap
JOIN flights f
    ON ap.icao_code = f.origin_icao
GROUP BY ap.airport_id, ap.airport_name
HAVING COUNT(f.flight_id) > 5
ORDER BY outbound_flights DESC;

#4. Top 3 destination airports by arriving flights
SELECT 
    ap.airport_name,
    ap.city,
    COUNT(f.flight_id) AS arriving_flights
FROM airports_info ap
JOIN flights f
    ON ap.icao_code = f.destination_icao
GROUP BY ap.airport_id, ap.airport_name, ap.city
ORDER BY arriving_flights DESC
LIMIT 3;
#5. Domestic or International using CASE WHEN

    SELECT 
    f.flight_number,
    origin.airport_name AS origin,
    destination.airport_name AS destination,
    CASE
        WHEN origin.country_name = destination.country_name
        THEN 'Domestic'
        ELSE 'International'
    END AS flight_type
FROM flights f
LEFT JOIN airports_info origin
    ON f.origin_icao = origin.icao_code
LEFT JOIN airports_info destination
    ON f.destination_icao = destination.icao_code;

    #If the airport names/countries are NULL for missing airports, that's because those airport records aren't in airports_info yet — not because the query is wrong.

# 6. 5 most recent arrivals at DEL

SELECT 
    f.flight_number,
    f.aircraft_registration AS aircraft,
    COALESCE(origin.airport_name, f.origin_icao) AS departure_airport,
    f.actual_arrival AS arrival_time
FROM flights f
LEFT JOIN airports_info origin
    ON f.origin_icao = origin.icao_code
WHERE f.destination_icao = 'VIDP'
ORDER BY f.actual_arrival DESC
LIMIT 5;

#7. Airports with no arriving flights
SELECT 
    ap.icao_code,
    ap.iata_code,
    ap.airport_name,
    ap.city
FROM airports_info ap
LEFT JOIN flights f
    ON ap.icao_code = f.destination_icao
WHERE f.destination_icao IS NULL;
#8. Number of flights by airline and status using CASE WHEN

SELECT 
    airline_code,
    SUM(CASE WHEN status = 'Arrived' THEN 1 ELSE 0 END) AS arrived_count,
    SUM(CASE WHEN status = 'Delayed' THEN 1 ELSE 0 END) AS delayed_count,
    SUM(CASE WHEN status = 'Canceled' THEN 1 ELSE 0 END) AS canceled_count,
    SUM(CASE WHEN status = 'Departed' THEN 1 ELSE 0 END) AS departed_count,
    SUM(CASE WHEN status = 'Approaching' THEN 1 ELSE 0 END) AS approaching_count
FROM flights
GROUP BY airline_code
ORDER BY airline_code;

# but the actual data has no On Time and uses Canceled, then to the correct one for my database:
SELECT 
    airline_code,
    SUM(CASE WHEN status = 'Delayed' THEN 1 ELSE 0 END) AS delayed_count,
    SUM(CASE WHEN status = 'Canceled' THEN 1 ELSE 0 END) AS canceled_count
FROM flights
GROUP BY airline_code
ORDER BY airline_code;

#9. All canceled flights

SELECT 
    f.flight_number,
    COALESCE(NULLIF(f.aircraft_registration, ''), 'Not Assigned') AS aircraft,
    COALESCE(origin.airport_name, f.origin_icao) AS departure_airport,
    COALESCE(destination.airport_name, f.destination_icao) AS arrival_airport,
    f.scheduled_departure
FROM flights f
LEFT JOIN airports_info origin
    ON f.origin_icao = origin.icao_code
LEFT JOIN airports_info destination
    ON f.destination_icao = destination.icao_code
WHERE f.status = 'Canceled'
ORDER BY f.scheduled_departure DESC;

# The canceled flights do not have aircraft registration information in the source data, so the aircraft field remains NULL rather than assigning an unverified aircraft.


# 10. City pairs with more than 2 different aircraft models


SELECT 
    COALESCE(origin.city, f.origin_icao) AS origin,
    COALESCE(destination.city, f.destination_icao) AS destination,
    COUNT(DISTINCT a.model) AS different_aircraft_models
FROM flights f
LEFT JOIN airports_info origin
    ON f.origin_icao = origin.icao_code
LEFT JOIN airports_info destination
    ON f.destination_icao = destination.icao_code
LEFT JOIN aircrafts_info a
    ON TRIM(f.aircraft_registration) = TRIM(a.registration)
GROUP BY 
    COALESCE(origin.city, f.origin_icao),
    COALESCE(destination.city, f.destination_icao)
HAVING COUNT(DISTINCT a.model) > 2
ORDER BY different_aircraft_models DESC;

#Because some ICAO codes are missing from airports_info, you can use the ICAO codes as a fallback


#11. Percentage of delayed flights for each destination airport

SELECT 
    COALESCE(a.airport_name, f.destination_icao) AS destination_airport,

    COUNT(*) AS total_arrivals,

    SUM(
        CASE 
            WHEN f.status = 'Delayed' THEN 1
            ELSE 0
        END
    ) AS delayed_flights,

    ROUND(
        SUM(
            CASE 
                WHEN f.status = 'Delayed' THEN 1
                ELSE 0
            END
        ) * 100.0 / COUNT(*),
        2
    ) AS delayed_percentage

FROM flights f

LEFT JOIN airports_info a
    ON f.destination_icao = a.icao_code

GROUP BY f.destination_icao, a.airport_name

ORDER BY delayed_percentage DESC;

#We discovered that many airport codes in your flights table are missing from airports_info. A normal JOIN could therefore remove flights and give you incomplete results.LEFT JOIN keeps all flights.


SELECT DATABASE();
SELECT COUNT(*) AS total_flights
FROM flights;
SELECT COUNT(*) AS total_airports
FROM airports_info;
SELECT COUNT(*) AS total_aircraft
FROM aircrafts_info;
SHOW DATABASES;