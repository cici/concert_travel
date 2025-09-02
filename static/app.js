// Concert Travel Planner JavaScript

class ConcertTravelApp {
    constructor() {
        this.currentWorkflowId = null;
        this.selectedConcert = null;
        this.aiSuggestions = [];
        this.artistSuggestionTimeout = null;
        this.shownMessages = new Set(); // Track shown messages to prevent duplicates
        this.init();
    }

    init() {
        this.bindEvents();
        this.setMinDate();
        this.initializeAIAssistant();
    }

    bindEvents() {
        // Form submission
        document.getElementById('travel-form').addEventListener('submit', (e) => {
            console.log('🎪 FORM SUBMIT: Form submitted, calling searchConcerts()');
            e.preventDefault();
            this.searchConcerts();
        });

        // Finalize button
        // Book selections button
        document.getElementById('book-btn').addEventListener('click', () => {
            this.bookSelections();
        });
        
        document.getElementById('finalize-btn').addEventListener('click', () => {
            this.finalizePlan();
        });

        // New search button
        document.getElementById('new-search-btn').addEventListener('click', () => {
            this.resetApp();
        });
    }

    setMinDate() {
        // Set minimum date to today
        const today = new Date().toISOString().split('T')[0];
        document.getElementById('start_date').min = today;
        document.getElementById('end_date').min = today;

        // Update end date minimum when start date changes
        document.getElementById('start_date').addEventListener('change', function() {
            document.getElementById('end_date').min = this.value;
        });
    }

    async searchConcerts() {
        console.log('🎪 ENTRY: searchConcerts() function called');
        
        const formData = new FormData(document.getElementById('travel-form'));
        console.log('📝 Form data collected');
        
        const travelRequest = {
            artist: formData.get('artist'),
            city: formData.get('city'),
            state_code: formData.get('state_code') || null,
            start_date: formData.get('start_date') || null,
            end_date: formData.get('end_date') || null,
            budget: formData.get('budget') ? parseFloat(formData.get('budget')) : null,
            origin_airport: formData.get('origin_airport') || null,
            guests: parseInt(formData.get('guests')),
            flexibility: formData.has('flexibility')
        };
        console.log('🎯 Travel request created:', travelRequest);

        this.showLoading('Searching for concerts...');
        console.log('⏳ Loading indicator shown');
        
        // Add 3 second delay for screen recording
        await new Promise(resolve => setTimeout(resolve, 3000));

        try {
            const response = await fetch('/api/search/concerts', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(travelRequest)
            });

            const result = await response.json();
            console.log('🎵 Concert search API response:', result);
            console.log('✅ Concert search success:', result.success);
            this.hideLoading();

            if (result.success) {
                console.log('🎉 Concert search successful, displaying concerts...');
                this.currentWorkflowId = result.workflow_id;
                console.log('📋 Set workflow ID:', this.currentWorkflowId);
                
                // AI suggestion based on results
                if (result.concerts.length > 3) {
                    this.showAISuggestion(`🎵 Great news! I found ${result.concerts.length} concerts for you. I'll show the best matches first.`, 'success');
                } else if (result.concerts.length === 0) {
                    this.showAISuggestion(`🔍 No concerts found for those criteria. Try expanding your date range or nearby cities.`, 'tip');
                } else {
                    this.showAISuggestion(`🎯 Found ${result.concerts.length} concerts that match your preferences!`, 'success');
                }
                
                this.displayConcerts(result.concerts);
                this.showStep(2);
            } else {
                console.error('❌ Concert search failed:', result.error);
                this.showError(result.error || 'Failed to search concerts');
            }
        } catch (error) {
            this.hideLoading();
            this.showError('Network error: ' + error.message);
        }
    }

    displayConcerts(concerts) {
        console.log('🎵 displayConcerts called with:', concerts);
        console.log('🎵 Number of concerts:', concerts.length);
        
        const concertsList = document.getElementById('concerts-list');
        concertsList.innerHTML = '';

        if (concerts.length === 0) {
            console.log('❌ No concerts to display');
            concertsList.innerHTML = '<p>No concerts found. Try adjusting your search criteria.</p>';
            return;
        }

        concerts.forEach((concert, index) => {
            console.log(`🎵 Processing concert ${index + 1}:`, concert);
            const concertCard = document.createElement('div');
            concertCard.className = 'concert-card';
            concertCard.onclick = () => {
                console.log('🎵 Concert card clicked!', concert);
                this.selectConcert(concert);
            };

            const venue = concert.venue || {};
            const priceRange = concert.price_ranges && concert.price_ranges.length > 0 
                ? concert.price_ranges[0] 
                : null;

            concertCard.innerHTML = `
                <h3>${concert.name || 'Concert Event'}</h3>
                <div class="venue">
                    <i class="fas fa-map-marker-alt"></i> 
                    ${venue.name || 'Venue TBA'}
                </div>
                <div class="venue">
                    ${venue.address || ''} ${venue.city || ''}, ${venue.state || ''}
                </div>
                <div class="date">
                    <i class="fas fa-calendar"></i> 
                    ${this.formatDate(concert.date)} ${concert.time ? 'at ' + concert.time : ''}
                </div>
                ${priceRange ? `
                    <div class="price">
                        $${priceRange.min || 'TBA'} - $${priceRange.max || 'TBA'}
                    </div>
                ` : ''}
            `;

            concertsList.appendChild(concertCard);
        });
    }

    async selectConcert(concert) {
        console.log('🎵 selectConcert called with:', concert);
        console.log('🎵 Concert ID:', concert.id);
        console.log('📋 Current workflow ID:', this.currentWorkflowId);
        
        // Remove previous selection
        document.querySelectorAll('.concert-card').forEach(card => {
            card.classList.remove('selected');
        });

        // Mark current selection
        event.currentTarget.classList.add('selected');
        this.selectedConcert = concert;

        this.showLoading('Searching for travel options...');

        try {
            // Select concert in workflow
            const selectResponse = await fetch(`/api/select/concert/${this.currentWorkflowId}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ event_id: concert.id })
            });

            const selectResult = await selectResponse.json();

            if (selectResult.success) {
                // Search for travel options
                console.log('🌍 Starting travel search for workflow:', this.currentWorkflowId);
                const travelResponse = await fetch(`/api/search/travel/${this.currentWorkflowId}`, {
                    method: 'POST'
                });
                console.log('🌍 Travel search response status:', travelResponse.status);

                const travelResult = await travelResponse.json();
                console.log('🌍 Travel search API response:', travelResult);
                console.log('✅ Travel search success:', travelResult.success);
                this.hideLoading();

                if (travelResult.success) {
                    console.log('🎉 Travel search successful, displaying options...');
                    
                    // AI suggestions for travel options
                    this.analyzeAndSuggestTravelOptions(travelResult.flights, travelResult.hotels);
                    
                    this.displayTravelOptions(travelResult.flights, travelResult.hotels);
                    this.showStep(3);
                } else {
                    console.error('❌ Travel search failed:', travelResult.error);
                    this.showError(travelResult.error || 'Failed to search travel options');
                }
            } else {
                this.hideLoading();
                this.showError(selectResult.error || 'Failed to select concert');
            }
        } catch (error) {
            this.hideLoading();
            this.showError('Network error: ' + error.message);
        }
    }

    displayTravelOptions(flights, hotels) {
        console.log('🔄 About to display flights and hotels...');
        console.log('✈️ Flights data:', flights);
        console.log('🏨 Hotels data:', hotels);
        
        this.displayFlights(flights);
        this.displayHotels(hotels);
    }

    displayFlights(flights) {
        console.log('✈️ displayFlights called with:', flights);
        console.log('✈️ Number of flights:', flights.length);
        
        const flightsList = document.getElementById('flights-list');
        flightsList.innerHTML = '';

        if (flights.length === 0) {
            console.log('❌ No flights to display');
            flightsList.innerHTML = '<p>No flights found.</p>';
            return;
        }

        flights.forEach((flight, index) => {
            console.log(`✈️ Processing flight ${index + 1}:`, flight);
            console.log(`✈️ Flight ID: ${flight.id}`);
            
            const flightCard = document.createElement('div');
            flightCard.className = 'option-card selectable-card';
            flightCard.dataset.flightId = flight.id;

            const outbound = flight.outbound || flight;
            const returnFlight = flight.return;

            flightCard.innerHTML = `
                <div class="price-tag">$${flight.total_price || flight.price}</div>
                <h4>${flight.airline} ${flight.flight_number || ''}</h4>
                <div class="details">
                    <div><strong>Outbound:</strong> ${this.formatFlightDate(outbound.departure_time)} ${outbound.departure_time?.split('T')[1]?.slice(0,5) || 'TBA'} - ${outbound.arrival_time?.split('T')[1]?.slice(0,5) || 'TBA'}</div>
                    <div>${outbound.departure_airport} → ${outbound.arrival_airport}</div>
                    <div>Duration: ${outbound.duration || 'TBA'} | Stops: ${outbound.stops || 0}</div>
                    ${returnFlight ? `
                        <div style="margin-top: 8px;"><strong>Return:</strong> ${this.formatFlightDate(returnFlight.departure_time)} ${returnFlight.departure_time?.split('T')[1]?.slice(0,5) || 'TBA'} - ${returnFlight.arrival_time?.split('T')[1]?.slice(0,5) || 'TBA'}</div>
                        <div>${returnFlight.departure_airport} → ${returnFlight.arrival_airport}</div>
                    ` : ''}
                    <div style="margin-top: 5px; color: #667eea;">${flight.baggage || 'Baggage info not available'}</div>
                </div>
                <button class="select-btn" onclick="app.selectFlight('${flight.id}'); console.log('Flight selection clicked:', '${flight.id}');">
                    <i class="fas fa-check"></i> Select
                </button>
            `;

            console.log(`✈️ Created flight card HTML:`, flightCard.innerHTML);
            flightsList.appendChild(flightCard);
        });
        
        console.log('✈️ All flight cards added to DOM');
    }

    displayHotels(hotels) {
        console.log('🏨 displayHotels called with:', hotels);
        console.log('🏨 Number of hotels:', hotels.length);
        
        const hotelsList = document.getElementById('hotels-list');
        hotelsList.innerHTML = '';

        if (hotels.length === 0) {
            console.log('❌ No hotels to display');
            hotelsList.innerHTML = '<p>No hotels found.</p>';
            return;
        }

        hotels.forEach((hotel, index) => {
            console.log(`🏨 Processing hotel ${index + 1}:`, hotel);
            console.log(`🏨 Hotel ID: ${hotel.id}`);
            
            const hotelCard = document.createElement('div');
            hotelCard.className = 'option-card selectable-card';
            hotelCard.dataset.hotelId = hotel.id;

            hotelCard.innerHTML = `
                <div class="price-tag">$${hotel.total_cost}/total</div>
                <h4>${hotel.name} ⭐${hotel.rating}</h4>
                <div class="details">
                    <div><i class="fas fa-map-marker-alt"></i> ${hotel.distance_from_venue} from venue</div>
                    <div><strong>$${hotel.price_per_night}/night</strong> × ${hotel.nights} nights</div>
                    <div>${hotel.address}</div>
                    <div style="margin-top: 5px;">
                        ${hotel.amenities?.slice(0, 3).join(', ')}
                        ${hotel.amenities?.length > 3 ? '...' : ''}
                    </div>
                    <div style="margin-top: 5px; color: #667eea; font-style: italic;">
                        "${hotel.reviews?.recent_review || 'No reviews available'}"
                    </div>
                </div>
                <button class="select-btn" onclick="app.selectHotel('${hotel.id}'); console.log('Hotel selection clicked:', '${hotel.id}');">
                    <i class="fas fa-check"></i> Select
                </button>
            `;

            hotelsList.appendChild(hotelCard);
        });
    }

    async selectFlight(flightId) {
        console.log('🛩️ selectFlight called with ID:', flightId);
        console.log('📋 Current workflow ID:', this.currentWorkflowId);
        console.log('🎯 Button clicked successfully!');
        
        if (!this.currentWorkflowId) {
            console.error('❌ No workflow ID found');
            this.showError('No active workflow found');
            return;
        }

        this.showLoading('Selecting flight...');

        try {
            const response = await fetch(`/api/select-flight/${this.currentWorkflowId}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ flight_id: flightId })
            });

            const result = await response.json();
            console.log('✅ Flight selection API response:', result);
            this.hideLoading();

            if (result.success) {
                console.log('🎉 Flight selection successful:', result.selected_flight);
                this.showSuccess(`Flight selected: ${result.selected_flight.airline} ${result.selected_flight.flight_number}`);
                
                // Update UI to show selected flight
                console.log('🎨 Updating flight UI for ID:', flightId);
                const allFlightCards = document.querySelectorAll('.selectable-card[data-flight-id]');
                console.log('📋 Found flight cards:', allFlightCards.length);
                
                allFlightCards.forEach(card => {
                    console.log('🔄 Removing selected class from card:', card.dataset.flightId);
                    card.classList.remove('selected');
                });
                
                const selectedCard = document.querySelector(`[data-flight-id="${flightId}"]`);
                console.log('🎯 Selected card found:', selectedCard);
                
                if (selectedCard) {
                    selectedCard.classList.add('selected');
                    console.log('✅ Added selected class to card');
                    
                    // Update select button
                    const selectBtn = selectedCard.querySelector('.select-btn');
                    console.log('🔘 Select button found:', selectBtn);
                    
                    if (selectBtn) {
                        selectBtn.innerHTML = '<i class="fas fa-check-circle"></i> Selected';
                        selectBtn.classList.add('selected');
                        selectBtn.disabled = true;
                        console.log('🎉 Button updated to Selected state');
                    }
                } else {
                    console.error('❌ Could not find selected card with ID:', flightId);
                }
                
                // Show book button if we have selections
                this.updateBookButtonVisibility();
            } else {
                this.showError(result.error || 'Failed to select flight');
            }
        } catch (error) {
            this.hideLoading();
            this.showError('Error selecting flight: ' + error.message);
        }
    }

    async selectHotel(hotelId) {
        console.log('🏨 selectHotel called with ID:', hotelId);
        console.log('📋 Current workflow ID:', this.currentWorkflowId);
        console.log('🎯 Button clicked successfully!');
        
        if (!this.currentWorkflowId) {
            console.error('❌ No workflow ID found');
            this.showError('No active workflow found');
            return;
        }

        this.showLoading('Selecting hotel...');

        try {
            const response = await fetch(`/api/select-hotel/${this.currentWorkflowId}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ hotel_id: hotelId })
            });

            const result = await response.json();
            console.log('✅ Hotel selection API response:', result);
            this.hideLoading();

            if (result.success) {
                console.log('🎉 Hotel selection successful:', result.selected_hotel);
                this.showSuccess(`Hotel selected: ${result.selected_hotel.name}`);
                
                // Update UI to show selected hotel
                console.log('🎨 Updating hotel UI for ID:', hotelId);
                const allHotelCards = document.querySelectorAll('.selectable-card[data-hotel-id]');
                console.log('📋 Found hotel cards:', allHotelCards.length);
                
                allHotelCards.forEach(card => {
                    console.log('🔄 Removing selected class from card:', card.dataset.hotelId);
                    card.classList.remove('selected');
                });
                
                const selectedCard = document.querySelector(`[data-hotel-id="${hotelId}"]`);
                console.log('🎯 Selected card found:', selectedCard);
                
                if (selectedCard) {
                    selectedCard.classList.add('selected');
                    console.log('✅ Added selected class to hotel card');
                    
                    // Update select button
                    const selectBtn = selectedCard.querySelector('.select-btn');
                    console.log('🔘 Hotel select button found:', selectBtn);
                    
                    if (selectBtn) {
                        selectBtn.innerHTML = '<i class="fas fa-check-circle"></i> Selected';
                        selectBtn.classList.add('selected');
                        selectBtn.disabled = true;
                        console.log('🎉 Hotel button updated to Selected state');
                    }
                } else {
                    console.error('❌ Could not find selected hotel card with ID:', hotelId);
                }
                
                // Show book button if we have selections
                this.updateBookButtonVisibility();
            } else {
                this.showError(result.error || 'Failed to select hotel');
            }
        } catch (error) {
            this.hideLoading();
            this.showError('Error selecting hotel: ' + error.message);
        }
    }

    updateBookButtonVisibility() {
        console.log('👀 Checking book button visibility...');
        
        // Debug: Check all flight cards
        const allFlightCards = document.querySelectorAll('.selectable-card[data-flight-id]');
        console.log('📋 All flight cards found:', allFlightCards.length);
        allFlightCards.forEach(card => {
            console.log('✈️ Flight card:', card.dataset.flightId, 'has selected class:', card.classList.contains('selected'));
        });
        
        // Debug: Check all hotel cards
        const allHotelCards = document.querySelectorAll('.selectable-card[data-hotel-id]');
        console.log('📋 All hotel cards found:', allHotelCards.length);
        allHotelCards.forEach(card => {
            console.log('🏨 Hotel card:', card.dataset.hotelId, 'has selected class:', card.classList.contains('selected'));
        });
        
        const hasFlightSelection = document.querySelector('.selectable-card[data-flight-id].selected') !== null;
        const hasHotelSelection = document.querySelector('.selectable-card[data-hotel-id].selected') !== null;
        console.log('✈️ Has flight selection:', hasFlightSelection);
        console.log('🏨 Has hotel selection:', hasHotelSelection);
        
        const bookBtn = document.getElementById('book-btn');
        console.log('🔘 Book button found:', bookBtn);
        
        if (hasFlightSelection || hasHotelSelection) {
            console.log('🎉 Enabling book button');
            bookBtn.disabled = false;
            bookBtn.style.opacity = '1';
        } else {
            console.log('❌ Disabling book button');
            bookBtn.disabled = true;
            bookBtn.style.opacity = '0.5';
        }
    }

    async bookSelections() {
        if (!this.currentWorkflowId) {
            this.showError('No active workflow found');
            return;
        }

        this.showLoading('Processing your booking... Please wait.');

        try {
            const response = await fetch(`/api/book-selections/${this.currentWorkflowId}`, {
                method: 'POST'
            });

            const result = await response.json();
            this.hideLoading();

            if (result.success) {
                console.log('🎉 Booking successful:', result);
                
                // Show detailed booking confirmation messages
                let confirmationMessages = [];
                if (result.bookings?.flight) {
                    confirmationMessages.push(`Flight booked! Confirmation: ${result.bookings.flight.confirmation_number}`);
                }
                if (result.bookings?.hotel) {
                    confirmationMessages.push(`Hotel booked! Confirmation: ${result.bookings.hotel.confirmation_number}`);
                }
                
                this.showSuccess(confirmationMessages.join(' | '));
                
                // Disable book buttons after successful booking
                const bookBtn = document.getElementById('book-btn');
                const finalBookBtn = document.getElementById('final-book-btn');
                
                if (bookBtn) {
                    bookBtn.disabled = true;
                    bookBtn.style.opacity = '0.5';
                    bookBtn.innerHTML = '<i class="fas fa-check"></i> Booked Successfully';
                }
                
                if (finalBookBtn) {
                    finalBookBtn.disabled = true;
                    finalBookBtn.style.opacity = '0.5';
                    finalBookBtn.innerHTML = '<i class="fas fa-check"></i> Booked Successfully';
                }
                
                // Display booking confirmations in the UI
                this.displayBookingConfirmations(result.bookings);
                
                // If we're on the final page, refresh the display to show confirmations
                if (document.getElementById('step-4').style.display === 'block') {
                    // Get updated plan and redisplay
                    this.refreshFinalPlan();
                }
            } else {
                this.showError(result.error || 'Failed to book selections');
            }
        } catch (error) {
            this.hideLoading();
            this.showError('Error booking selections: ' + error.message);
        }
    }

    displayBookingConfirmations(bookings) {
        const travelSection = document.querySelector('.travel-options');
        
        // Remove existing booking confirmations
        const existingConfirmations = document.querySelector('.booking-confirmations');
        if (existingConfirmations) {
            existingConfirmations.remove();
        }
        
        // Create booking confirmations section
        const confirmationsSection = document.createElement('div');
        confirmationsSection.className = 'booking-confirmations';
        confirmationsSection.innerHTML = `
            <h3><i class="fas fa-check-circle" style="color: #4CAF50;"></i> Booking Confirmations</h3>
            <div class="confirmations-grid">
                ${bookings.flight ? `
                    <div class="confirmation-card">
                        <h4><i class="fas fa-plane"></i> Flight Booked</h4>
                        <p><strong>Confirmation:</strong> ${bookings.flight.confirmation_number}</p>
                        <p><strong>Flight:</strong> ${bookings.flight.flight_details.airline} ${bookings.flight.flight_details.flight_number}</p>
                        <p><strong>Route:</strong> ${bookings.flight.flight_details.route}</p>
                        <p><strong>Price:</strong> $${bookings.flight.flight_details.price}</p>
                    </div>
                ` : ''}
                ${bookings.hotel ? `
                    <div class="confirmation-card">
                        <h4><i class="fas fa-bed"></i> Hotel Booked</h4>
                        <p><strong>Confirmation:</strong> ${bookings.hotel.confirmation_number}</p>
                        <p><strong>Hotel:</strong> ${bookings.hotel.hotel_details.name}</p>
                        <p><strong>Address:</strong> ${bookings.hotel.hotel_details.address}</p>
                        <p><strong>Nights:</strong> ${bookings.hotel.hotel_details.nights}</p>
                        <p><strong>Total:</strong> $${bookings.hotel.hotel_details.total_cost}</p>
                    </div>
                ` : ''}
            </div>
        `;
        
        travelSection.appendChild(confirmationsSection);
    }

    async finalizePlan() {
        if (!this.currentWorkflowId) {
            this.showError('No active workflow found');
            return;
        }

        this.showLoading('Finalizing your travel plan...');

        try {
            const response = await fetch(`/api/finalize/${this.currentWorkflowId}`, {
                method: 'POST'
            });

            const result = await response.json();
            this.hideLoading();

            if (result.success) {
                this.displayFinalPlan(result.travel_plan);
                this.showStep(4);
            } else {
                this.showError('Failed to finalize travel plan');
            }
        } catch (error) {
            this.hideLoading();
            this.showError('Network error: ' + error.message);
        }
    }

    async refreshFinalPlan() {
        if (!this.currentWorkflowId) {
            return;
        }

        try {
            const response = await fetch(`/api/finalize/${this.currentWorkflowId}`, {
                method: 'POST'
            });

            const result = await response.json();

            if (result.success) {
                this.displayFinalPlan(result.travel_plan);
            }
        } catch (error) {
            console.error('Failed to refresh final plan:', error);
        }
    }

    displayFinalPlan(plan) {
        console.log('📋 displayFinalPlan called with:', plan);
        const finalPlan = document.getElementById('final-plan');
        finalPlan.innerHTML = '';

        // Concert Section
        if (plan.concerts && plan.concerts.length > 0) {
            const concertSection = document.createElement('div');
            concertSection.className = 'plan-section';
            
            let concertsHtml = `<h3><i class="fas fa-music"></i> Selected Concerts (${plan.concerts.length})</h3>`;
            
            plan.concerts.forEach((concert, index) => {
                concertsHtml += `
                    <div class="concert-summary" style="margin-bottom: 15px; padding: 10px; border-left: 3px solid #007bff;">
                        <p><strong>${concert.name}</strong></p>
                        <p><i class="fas fa-calendar"></i> ${this.formatDate(concert.date)}</p>
                        <p><i class="fas fa-map-marker-alt"></i> ${concert.venue_name}</p>
                        <p>${concert.venue_address}, ${concert.venue_city}, ${concert.venue_state}</p>
                    </div>
                `;
            });
            
            concertSection.innerHTML = concertsHtml;
            finalPlan.appendChild(concertSection);
        }

        // Selected Flight Section
        if (plan.selected_flight) {
            console.log('✈️ Displaying selected flight:', plan.selected_flight);
            const flightSection = document.createElement('div');
            flightSection.className = 'plan-section';
            flightSection.innerHTML = `
                <h3><i class="fas fa-plane"></i> Selected Flight</h3>
                <div class="selected-item">
                    <p><strong>${plan.selected_flight.airline} ${plan.selected_flight.flight_number}</strong></p>
                    <p><i class="fas fa-clock"></i> ${this.formatFlightDateTime(plan.selected_flight.departure_time)} - ${this.formatFlightTime(plan.selected_flight.arrival_time)}</p>
                    <p><i class="fas fa-route"></i> ${plan.selected_flight.origin} → ${plan.selected_flight.destination}</p>
                    <p><i class="fas fa-dollar-sign"></i> $${plan.selected_flight.price}</p>
                    <p><i class="fas fa-hourglass-half"></i> ${plan.selected_flight.duration} | Stops: ${plan.selected_flight.stops}</p>
                </div>
            `;
            finalPlan.appendChild(flightSection);
        }

        // Selected Hotel Section  
        if (plan.selected_hotel) {
            console.log('🏨 Displaying selected hotel:', plan.selected_hotel);
            const hotelSection = document.createElement('div');
            hotelSection.className = 'plan-section';
            hotelSection.innerHTML = `
                <h3><i class="fas fa-bed"></i> Selected Hotel</h3>
                <div class="selected-item">
                    <p><strong>${plan.selected_hotel.name} ⭐${plan.selected_hotel.rating}</strong></p>
                    <p><i class="fas fa-map-marker-alt"></i> ${plan.selected_hotel.address}</p>
                    <p><i class="fas fa-walking"></i> ${plan.selected_hotel.distance_from_venue} from venue</p>
                    <p><i class="fas fa-dollar-sign"></i> $${plan.selected_hotel.price_per_night}/night × ${plan.selected_hotel.nights} nights</p>
                    <p><strong>Total: $${plan.selected_hotel.total_cost}</strong></p>
                </div>
            `;
            finalPlan.appendChild(hotelSection);
        }

        // Booking Confirmations Section - Make this prominent
        if (plan.flight_booking || plan.hotel_booking) {
            const bookingSection = document.createElement('div');
            bookingSection.className = 'plan-section';
            bookingSection.style.backgroundColor = '#f8fff9';
            bookingSection.style.borderColor = '#4CAF50';
            bookingSection.style.borderWidth = '3px';
            bookingSection.style.marginBottom = '300px'; // Large margin to force scrolling
            bookingSection.style.paddingBottom = '100px'; // Extra padding for better visibility
            bookingSection.style.minHeight = '200px'; // Ensure section has substantial height
            
            let bookingHtml = `
                <h2 style="color: #4CAF50; margin-bottom: 20px; text-align: center;">
                    <i class="fas fa-check-circle"></i> Booking Confirmed!
                </h2>
            `;
            
            if (plan.flight_booking) {
                bookingHtml += `
                    <div class="booking-confirmation" style="background: white; padding: 15px; margin: 10px 0; border-radius: 8px; border-left: 4px solid #4CAF50;">
                        <h4><i class="fas fa-plane"></i> Flight Booking</h4>
                        <p><strong>Confirmation Number:</strong> <span style="font-size: 1.2em; color: #4CAF50; font-weight: bold;">${plan.flight_booking.confirmation_number}</span></p>
                        <p><strong>Status:</strong> <span style="color: #4CAF50; text-transform: capitalize;">${plan.flight_booking.status}</span></p>
                        <p><strong>Booking Date:</strong> ${new Date(plan.flight_booking.booking_date).toLocaleDateString()}</p>
                    </div>
                `;
            }
            
            if (plan.hotel_booking) {
                bookingHtml += `
                    <div class="booking-confirmation" style="background: white; padding: 15px; margin: 10px 0; border-radius: 8px; border-left: 4px solid #4CAF50;">
                        <h4><i class="fas fa-bed"></i> Hotel Booking</h4>
                        <p><strong>Confirmation Number:</strong> <span style="font-size: 1.2em; color: #4CAF50; font-weight: bold;">${plan.hotel_booking.confirmation_number}</span></p>
                        <p><strong>Status:</strong> <span style="color: #4CAF50; text-transform: capitalize;">${plan.hotel_booking.status}</span></p>
                        <p><strong>Booking Date:</strong> ${new Date(plan.hotel_booking.booking_date).toLocaleDateString()}</p>
                    </div>
                `;
            }
            
            bookingSection.innerHTML = bookingHtml;
            finalPlan.appendChild(bookingSection);
            
            // Force scroll by adding content directly to body after a delay
            setTimeout(() => {
                const bodyScrollForcer = document.createElement('div');
                bodyScrollForcer.id = 'scroll-forcer';
                bodyScrollForcer.style.height = '1000px';
                bodyScrollForcer.style.width = '100%';
                bodyScrollForcer.style.backgroundColor = 'transparent';
                bodyScrollForcer.style.position = 'relative';
                bodyScrollForcer.innerHTML = '<div style="position: absolute; bottom: 20px; left: 50%; transform: translateX(-50%); color: rgba(255,255,255,0.7); text-align: center;">Scroll up to see booking confirmations ↑</div>';
                document.body.appendChild(bodyScrollForcer);
                
                // Also force document height
                document.body.style.minHeight = 'calc(100vh + 1000px)';
                
                console.log('Added scroll forcer element');
            }, 100);
            
            // Force scroll by adding a spacer element
            const scrollSpacer = document.createElement('div');
            scrollSpacer.style.height = '500px';
            scrollSpacer.style.backgroundColor = 'transparent';
            finalPlan.appendChild(scrollSpacer);
        }

        // Only show summary if no bookings were made
        if (!plan.flight_booking && !plan.hotel_booking) {
            const summarySection = document.createElement('div');
            summarySection.className = 'plan-section';
            summarySection.innerHTML = `
                <h3><i class="fas fa-list"></i> Trip Summary</h3>
                <p><strong>Selected Flight:</strong> ${plan.selected_flight ? 'Yes - Ready to Book' : 'None'}</p>
                <p><strong>Selected Hotel:</strong> ${plan.selected_hotel ? 'Yes - Ready to Book' : 'None'}</p>
                <p><strong>Status:</strong> ${plan.status}</p>
            `;
            
            // Add book button if there are selections to book
            if (plan.selected_flight || plan.selected_hotel) {
                const bookButtonContainer = document.createElement('div');
                bookButtonContainer.style.textAlign = 'center';
                bookButtonContainer.style.marginTop = '20px';
                
                const bookButton = document.createElement('button');
                bookButton.id = 'final-book-btn';
                bookButton.className = 'btn btn-success';
                bookButton.innerHTML = '<i class="fas fa-credit-card"></i> Book Selected Options';
                bookButton.onclick = () => this.bookSelections();
                
                bookButtonContainer.appendChild(bookButton);
                summarySection.appendChild(bookButtonContainer);
            }
            
            finalPlan.appendChild(summarySection);
        }

        // Total Cost
        if (plan.total_estimated_cost) {
            const costSection = document.createElement('div');
            costSection.className = 'total-cost';
            costSection.innerHTML = `
                <h3>Estimated Total Cost</h3>
                <div style="font-size: 1.5em;">$${plan.total_estimated_cost.toLocaleString()}</div>
            `;
            finalPlan.appendChild(costSection);
        }
    }

    showStep(stepNumber) {
        // Hide all steps
        document.querySelectorAll('.step').forEach(step => {
            step.style.display = 'none';
        });

        // Show target step
        document.getElementById(`step-${stepNumber}`).style.display = 'block';
    }

    showLoading(message = 'Loading...') {
        const loading = document.getElementById('loading');
        loading.querySelector('p').textContent = message;
        loading.style.display = 'flex';
    }

    hideLoading() {
        document.getElementById('loading').style.display = 'none';
    }

    showError(message) {
        const errorDiv = document.getElementById('error-message');
        document.getElementById('error-text').textContent = message;
        errorDiv.style.display = 'flex';
        
        // Auto-hide after 5 seconds
        setTimeout(() => {
            errorDiv.style.display = 'none';
        }, 5000);
    }

    showSuccess(message) {
        // Create success message element if it doesn't exist
        let successDiv = document.getElementById('success-message');
        if (!successDiv) {
            successDiv = document.createElement('div');
            successDiv.id = 'success-message';
            successDiv.className = 'success-message';
            successDiv.style.cssText = `
                background: #4CAF50;
                color: white;
                padding: 15px;
                border-radius: 8px;
                margin: 20px 0;
                display: flex;
                align-items: center;
                gap: 10px;
                position: fixed;
                top: 20px;
                right: 20px;
                z-index: 2000;
                box-shadow: 0 4px 12px rgba(76, 175, 80, 0.3);
            `;
            successDiv.innerHTML = `<i class="fas fa-check-circle"></i><span id="success-text"></span>`;
            document.body.appendChild(successDiv);
        }
        
        document.getElementById('success-text').textContent = message;
        successDiv.style.display = 'flex';
        
        // Auto-hide after 3 seconds
        setTimeout(() => {
            successDiv.style.display = 'none';
        }, 3000);
    }

    formatDate(dateString) {
        if (!dateString) return 'Date TBA';
        
        try {
            const date = new Date(dateString);
            return date.toLocaleDateString('en-US', {
                weekday: 'long',
                year: 'numeric',
                month: 'long',
                day: 'numeric'
            });
        } catch (error) {
            return dateString;
        }
    }

    formatFlightDate(dateTimeString) {
        if (!dateTimeString) return '';
        
        try {
            const date = new Date(dateTimeString);
            return date.toLocaleDateString('en-US', {
                month: 'short',
                day: 'numeric'
            });
        } catch (error) {
            return '';
        }
    }

    formatFlightTime(dateTimeString) {
        if (!dateTimeString) return 'TBA';
        
        try {
            const date = new Date(dateTimeString);
            return date.toLocaleTimeString('en-US', {
                hour: '2-digit',
                minute: '2-digit',
                hour12: true
            });
        } catch (error) {
            return dateTimeString;
        }
    }

    formatFlightDateTime(dateTimeString) {
        if (!dateTimeString) return 'TBA';
        
        try {
            const date = new Date(dateTimeString);
            return date.toLocaleDateString('en-US', {
                month: 'short',
                day: 'numeric'
            }) + ' ' + date.toLocaleTimeString('en-US', {
                hour: '2-digit',
                minute: '2-digit',
                hour12: true
            });
        } catch (error) {
            return dateTimeString;
        }
    }

    initializeAIAssistant() {
        // Create AI assistant container if it doesn't exist
        if (!document.getElementById('ai-assistant')) {
            const assistantContainer = document.createElement('div');
            assistantContainer.id = 'ai-assistant';
            assistantContainer.className = 'ai-assistant';
            assistantContainer.innerHTML = `
                <div class="ai-assistant-header">
                    <div class="ai-avatar">🤖</div>
                    <span class="ai-name">AI Travel Assistant</span>
                    <button class="ai-close" onclick="app.hideAIAssistant()">×</button>
                </div>
                <div class="ai-assistant-content" id="ai-assistant-content">
                    <div class="ai-message">
                        <span class="ai-icon">✨</span>
                        <span>Hi! I'm your AI travel assistant. I'll help you find the perfect concert trip with smart suggestions along the way.</span>
                    </div>
                </div>
            `;
            document.body.appendChild(assistantContainer);
        }
        
        // Add smart form field monitoring
        this.addSmartFormListeners();
    }

    addSmartFormListeners() {
        // Artist field suggestions
        const artistField = document.getElementById('artist');
        artistField.addEventListener('input', (e) => {
            this.checkArtistSuggestions(e.target.value);
        });
        
        // Budget field suggestions
        const budgetField = document.getElementById('budget');
        budgetField.addEventListener('input', (e) => {
            this.checkBudgetSuggestions(e.target.value);
        });
        
        // Date field suggestions
        const startDateField = document.getElementById('start_date');
        const endDateField = document.getElementById('end_date');
        
        startDateField.addEventListener('change', (e) => {
            this.checkDateSuggestions(e.target.value);
        });
        
        endDateField.addEventListener('change', (e) => {
            this.checkDateRangeSuggestions(startDateField.value, e.target.value);
        });
    }

    checkArtistSuggestions(artist) {
        if (artist.length >= 4) {  // Increased to 4 characters to reduce API calls
            // Clear any existing timeout
            if (this.artistSuggestionTimeout) {
                clearTimeout(this.artistSuggestionTimeout);
            }
            
            // Debounce the API call
            this.artistSuggestionTimeout = setTimeout(() => {
                this.getAIArtistSuggestions(artist);
            }, 1000); // Wait 1 second after user stops typing
        }
    }

    async getAIArtistSuggestions(artist) {
        try {
            console.log('🎵 Getting AI suggestions for artist:', artist);
            
            const response = await fetch('/api/similar-artists', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ artist: artist })
            });
            
            const result = await response.json();
            console.log('🎵 AI artist suggestions result:', result);
            console.log('🎵 Result success:', result.success);
            console.log('🎵 Similar artists:', result.similar_artists);
            console.log('🎵 Similar artists length:', result.similar_artists?.length);
            console.log('🎵 Result error:', result.error);
            
            if (result.success && result.similar_artists && result.similar_artists.length > 0) {
                console.log('🎉 Showing AI suggestion with artists:', result.similar_artists);
                this.showAISuggestion(`🎵 AI suggests similar artists: ${result.similar_artists.join(', ')}`, 'suggestion');
            } else if (result.error) {
                console.error('Error getting AI artist suggestions:', result.error);
                // Fall back to basic suggestion
                this.showAISuggestion(`🤖 I'm analyzing similar artists for "${artist}"...`, 'tip');
            } else {
                console.log('🤔 No success, no error - unexpected result format');
                console.log('🤔 Full result object:', JSON.stringify(result, null, 2));
            }
            
        } catch (error) {
            console.error('Error calling similar artists API:', error);
            // Fail gracefully - don't show error to user, just don't show suggestions
        }
    }

    checkBudgetSuggestions(budget) {
        const budgetNum = parseFloat(budget);
        if (budgetNum < 500) {
            this.showAISuggestion(`💰 Tip: Consider nearby cities or off-peak dates to stretch your budget further!`, 'tip');
        } else if (budgetNum > 3000) {
            this.showAISuggestion(`✨ With your budget, I can find premium experiences like VIP packages or luxury hotels!`, 'tip');
        } else if (budgetNum >= 1000 && budgetNum <= 2000) {
            this.showAISuggestion(`👍 Great budget range! This typically covers flights, hotel, and good concert tickets.`, 'tip');
        }
    }

    checkDateSuggestions(startDate) {
        const date = new Date(startDate);
        const dayOfWeek = date.getDay();
        const month = date.getMonth();
        
        // Weekend vs weekday suggestions
        if (dayOfWeek === 5 || dayOfWeek === 6) { // Friday or Saturday
            this.showAISuggestion(`🎉 Weekend shows are popular! Booking early is recommended for better prices.`, 'tip');
        } else if (dayOfWeek >= 1 && dayOfWeek <= 4) { // Monday-Thursday
            this.showAISuggestion(`💡 Weekday shows often have better flight deals and hotel rates!`, 'tip');
        }
        
        // Seasonal suggestions
        if (month >= 5 && month <= 7) { // Summer
            this.showAISuggestion(`☀️ Summer is peak concert season - expect higher prices but more show options!`, 'tip');
        } else if (month >= 11 || month <= 1) { // Winter
            this.showAISuggestion(`❄️ Winter concerts are less common but often have better travel deals!`, 'tip');
        }
    }

    checkDateRangeSuggestions(startDate, endDate) {
        if (startDate && endDate) {
            const start = new Date(startDate);
            const end = new Date(endDate);
            const diffDays = Math.ceil((end - start) / (1000 * 60 * 60 * 24));
            
            if (diffDays > 5) {
                this.showAISuggestion(`🏖️ Extended trip detected! I'll prioritize hotels with good amenities and location.`, 'tip');
            } else if (diffDays === 1) {
                this.showAISuggestion(`⚡ Quick trip! I'll focus on flights with convenient times and nearby hotels.`, 'tip');
            }
        }
    }

    showAISuggestion(message, type = 'tip') {
        // Create a hash of the message to check for duplicates
        const messageHash = this.hashMessage(message);
        
        // Don't show if we've already shown this message
        if (this.shownMessages.has(messageHash)) {
            console.log('🤖 Skipping duplicate message:', message);
            return;
        }
        
        // Add to shown messages
        this.shownMessages.add(messageHash);
        
        const content = document.getElementById('ai-assistant-content');
        const messageDiv = document.createElement('div');
        messageDiv.className = `ai-message ai-${type}`;
        
        const icon = type === 'tip' ? '💡' : type === 'suggestion' ? '✨' : type === 'success' ? '🎉' : '🤖';
        messageDiv.innerHTML = `
            <span class="ai-icon">${icon}</span>
            <span>${message}</span>
        `;
        
        content.appendChild(messageDiv);
        
        // Show assistant if hidden
        const assistant = document.getElementById('ai-assistant');
        assistant.classList.add('visible');
        
        // Auto-hide after 8 seconds for tips
        if (type === 'tip') {
            setTimeout(() => {
                messageDiv.style.opacity = '0.6';
            }, 8000);
        }
        
        // Scroll to latest message
        content.scrollTop = content.scrollHeight;
        
        // Limit total messages (keep last 10)
        this.limitAIMessages(content);
    }

    hashMessage(message) {
        // Create a simple hash of the message content (ignoring dynamic parts like numbers)
        const normalized = message
            .replace(/\d+/g, 'X') // Replace numbers with X
            .replace(/\$[\d,]+/g, '$X') // Replace prices with $X
            .toLowerCase()
            .trim();
        
        let hash = 0;
        for (let i = 0; i < normalized.length; i++) {
            const char = normalized.charCodeAt(i);
            hash = ((hash << 5) - hash) + char;
            hash = hash & hash; // Convert to 32bit integer
        }
        return hash.toString();
    }

    limitAIMessages(content) {
        const messages = content.querySelectorAll('.ai-message');
        if (messages.length > 10) {
            // Remove oldest messages, keep newest 8
            for (let i = 0; i < messages.length - 8; i++) {
                messages[i].remove();
            }
        }
    }

    hideAIAssistant() {
        const assistant = document.getElementById('ai-assistant');
        assistant.classList.remove('visible');
    }

    showAIAssistant() {
        const assistant = document.getElementById('ai-assistant');
        assistant.classList.add('visible');
    }

    analyzeAndSuggestTravelOptions(flights, hotels) {
        // Analyze flights
        if (flights && flights.length > 0) {
            const cheapestFlight = flights.reduce((min, flight) => 
                (flight.total_price || flight.price) < (min.total_price || min.price) ? flight : min
            );
            const mostExpensiveFlight = flights.reduce((max, flight) => 
                (flight.total_price || flight.price) > (max.total_price || max.price) ? flight : max
            );
            
            const priceDiff = (mostExpensiveFlight.total_price || mostExpensiveFlight.price) - 
                             (cheapestFlight.total_price || cheapestFlight.price);
            
            if (priceDiff > 100) {
                this.showAISuggestion(`✈️ I found flights ranging from $${cheapestFlight.total_price || cheapestFlight.price} to $${mostExpensiveFlight.total_price || mostExpensiveFlight.price}. The ${cheapestFlight.airline} option offers great savings!`, 'tip');
            }
            
            // Check for direct flights
            const directFlights = flights.filter(f => f.outbound?.stops === 0 || f.stops === 0);
            if (directFlights.length > 0 && directFlights.length < flights.length) {
                this.showAISuggestion(`🎯 I found ${directFlights.length} direct flight${directFlights.length > 1 ? 's' : ''} - these are usually more convenient!`, 'tip');
            }
        }
        
        // Analyze hotels
        if (hotels && hotels.length > 0) {
            const nearVenueHotels = hotels.filter(h => {
                const distance = h.distance_from_venue;
                return distance && (distance.includes('0.') || distance.includes('1 mile') || distance.includes('0 mile'));
            });
            
            if (nearVenueHotels.length > 0) {
                this.showAISuggestion(`🏨 I found ${nearVenueHotels.length} hotel${nearVenueHotels.length > 1 ? 's' : ''} within walking distance of the venue - perfect for avoiding transportation hassles!`, 'tip');
            }
            
            const highRatedHotels = hotels.filter(h => h.rating >= 4.5);
            if (highRatedHotels.length > 0) {
                this.showAISuggestion(`⭐ ${highRatedHotels.length} highly-rated hotels (4.5+ stars) available - these tend to have excellent service and amenities.`, 'tip');
            }
        }
        
        // Overall suggestion
        setTimeout(() => {
            this.showAISuggestion(`🤖 I've analyzed ${flights?.length || 0} flights and ${hotels?.length || 0} hotels. Select your preferences and I'll help you book the perfect combination!`, 'suggestion');
        }, 2000);
    }

    resetApp() {
        this.currentWorkflowId = null;
        this.selectedConcert = null;
        document.getElementById('travel-form').reset();
        this.showStep(1);
        this.hideLoading();
        document.getElementById('error-message').style.display = 'none';
        
        // Reset AI assistant and clear shown messages
        this.shownMessages.clear();
        const content = document.getElementById('ai-assistant-content');
        if (content) {
            content.innerHTML = `
                <div class="ai-message">
                    <span class="ai-icon">✨</span>
                    <span>Ready for another concert adventure? I'm here to help!</span>
                </div>
            `;
        }
    }
}

// Initialize the app when the page loads
document.addEventListener('DOMContentLoaded', () => {
    console.log('🌟 DOM LOADED: Initializing ConcertTravelApp');
    window.app = new ConcertTravelApp();
    console.log('✅ App initialized and assigned to window.app');
    
    // Scroll bars are now handled by inline HTML styles
});