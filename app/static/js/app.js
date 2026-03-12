// Sahayak AI Teaching Assistant JavaScript

// Global variables
let currentSection = null;

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    console.log('Sahayak AI Teaching Assistant loaded');
    initializeEventListeners();
});

// Initialize event listeners
function initializeEventListeners() {
    // Content generation form
    const contentForm = document.getElementById('contentForm');
    if (contentForm) {
        contentForm.addEventListener('submit', handleContentGeneration);
    }

    // Visual aid generation form
    const visualForm = document.getElementById('visualForm');
    if (visualForm) {
        visualForm.addEventListener('submit', handleVisualGeneration);
    }

    // Worksheet generation form
    const worksheetForm = document.getElementById('worksheetForm');
    if (worksheetForm) {
        worksheetForm.addEventListener('submit', handleWorksheetGeneration);
    }

    // Knowledge base form
    const knowledgeForm = document.getElementById('knowledgeForm');
    if (knowledgeForm) {
        knowledgeForm.addEventListener('submit', handleKnowledgeQuery);
    }

    // Text-to-speech form
    const ttsForm = document.getElementById('ttsForm');
    if (ttsForm) {
        ttsForm.addEventListener('submit', handleTextToSpeech);
    }

    // Reading assessment form
    const readingForm = document.getElementById('readingForm');
    if (readingForm) {
        readingForm.addEventListener('submit', handleReadingAssessment);
    }

    // Educational games form
    const gameForm = document.getElementById('gameForm');
    if (gameForm) {
        gameForm.addEventListener('submit', handleGameGeneration);
    }

    // Lesson planner form
    const lessonForm = document.getElementById('lessonForm');
    if (lessonForm) {
        lessonForm.addEventListener('submit', handleLessonPlanning);
    }
}

// Show different sections
function showContentGeneration() {
    hideAllSections();
    document.getElementById('content-generation').style.display = 'block';
    currentSection = 'content-generation';
}

function showWorksheetCreator() {
    hideAllSections();
    document.getElementById('worksheet-creator').style.display = 'block';
    currentSection = 'worksheet-creator';
}

function showKnowledgeBase() {
    hideAllSections();
    document.getElementById('knowledge-base').style.display = 'block';
    currentSection = 'knowledge-base';
}

function showVisualAids() {
    hideAllSections();
    document.getElementById('visual-aids').style.display = 'block';
    currentSection = 'visual-aids';
}

function hideAllSections() {
    const sections = document.querySelectorAll('.section-content');
    sections.forEach(section => {
        section.style.display = 'none';
    });
}

// Handle content generation
async function handleContentGeneration(event) {
    event.preventDefault();
    
    const prompt = document.getElementById('contentPrompt').value;
    const language = document.getElementById('contentLanguage').value;
    const gradeLevel = Array.from(document.getElementById('gradeLevel').selectedOptions).map(option => parseInt(option.value));
    const subject = document.getElementById('subject').value;
    
    if (!prompt.trim()) {
        showAlert('Please enter a content request', 'warning');
        return;
    }
    
    const submitButton = event.target.querySelector('button[type="submit"]');
    const originalText = submitButton.innerHTML;
    
    try {
        // Show loading state
        submitButton.innerHTML = '<span class="loading"></span> Generating...';
        submitButton.disabled = true;
        
        const response = await fetch('/api/v1/content/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                prompt: prompt,
                language: language,
                grade_levels: gradeLevel.length > 0 ? gradeLevel : [1, 2, 3, 4, 5],
                subject: subject || null,
                content_type: 'story'
            })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        displayContentResult(data);
        
    } catch (error) {
        console.error('Error generating content:', error);
        showAlert('Error generating content. Please try again.', 'danger');
    } finally {
        // Restore button state
        submitButton.innerHTML = originalText;
        submitButton.disabled = false;
    }
}

// Display content generation result
function displayContentResult(data) {
    const resultDiv = document.getElementById('contentResult');
    const contentDiv = document.getElementById('generatedContent');
    
    contentDiv.innerHTML = `
        <h6>Language: ${data.language}</h6>
        <h6>Grade Level: ${data.grade_level}</h6>
        ${data.subject ? `<h6>Subject: ${data.subject}</h6>` : ''}
        <hr>
        <p>${data.content}</p>
        ${data.metadata ? `<small class="text-muted">Generated for: ${data.metadata.prompt}</small>` : ''}
    `;
    
    resultDiv.style.display = 'block';
    resultDiv.scrollIntoView({ behavior: 'smooth' });
}

// Handle visual aid generation
async function handleVisualGeneration(event) {
    event.preventDefault();

    const description = document.getElementById('visualDescription').value;
    const type = document.getElementById('visualType').value;
    const style = document.getElementById('visualStyle').value;
    const language = document.getElementById('visualLanguage').value;

    if (!description.trim()) {
        showAlert('Please enter a description for the visual aid', 'warning');
        return;
    }

    const submitButton = event.target.querySelector('button[type="submit"]');
    const originalText = submitButton.innerHTML;

    try {
        // Show loading state
        submitButton.innerHTML = '<span class="loading"></span> Generating...';
        submitButton.disabled = true;

        const response = await fetch('/api/v1/visual/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                description: description,
                type: type,
                style: style,
                language: language
            })
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        displayVisualResult(data);

    } catch (error) {
        console.error('Error generating visual aid:', error);
        showAlert('Error generating visual aid. Please try again.', 'danger');
    } finally {
        // Restore button state
        submitButton.innerHTML = originalText;
        submitButton.disabled = false;
    }
}

// Display visual aid generation result
function displayVisualResult(data) {
    const resultDiv = document.getElementById('visualResult');
    const imageDiv = document.getElementById('visualImage');
    const instructionsP = document.getElementById('visualInstructions');
    const materialsUl = document.getElementById('visualMaterials');
    const stepsOl = document.getElementById('visualSteps');

    // Display image
    imageDiv.innerHTML = `
        <img src="${data.image_url}" alt="${data.description}"
             class="img-fluid rounded border" style="max-width: 100%;">
        <p class="mt-2 text-muted">${data.description}</p>
    `;

    // Display instructions
    instructionsP.textContent = data.instructions;

    // Display materials
    materialsUl.innerHTML = '';
    data.materials_needed.forEach(material => {
        const li = document.createElement('li');
        li.textContent = material;
        materialsUl.appendChild(li);
    });

    // Display steps
    stepsOl.innerHTML = '';
    data.drawing_steps.forEach(step => {
        const li = document.createElement('li');
        li.textContent = step;
        stepsOl.appendChild(li);
    });

    resultDiv.style.display = 'block';
    resultDiv.scrollIntoView({ behavior: 'smooth' });
}

// Handle text-to-speech conversion
async function handleTextToSpeech(event) {
    event.preventDefault();

    const text = document.getElementById('ttsText').value;
    const language = document.getElementById('ttsLanguage').value;

    if (!text.trim()) {
        showAlert('Please enter text to convert', 'warning');
        return;
    }

    const submitButton = event.target.querySelector('button[type="submit"]');
    const originalText = submitButton.innerHTML;

    try {
        submitButton.innerHTML = '<span class="loading"></span> Generating Speech...';
        submitButton.disabled = true;

        const response = await fetch('/api/v1/audio/text-to-speech', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                text: text,
                language: language,
                voice_speed: 'normal',
                voice_type: 'female'
            })
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        displayTTSResult(data);

    } catch (error) {
        console.error('Error generating speech:', error);
        showAlert('Error generating speech. Please try again.', 'danger');
    } finally {
        submitButton.innerHTML = originalText;
        submitButton.disabled = false;
    }
}

// Handle reading assessment
async function handleReadingAssessment(event) {
    event.preventDefault();

    const expectedText = document.getElementById('expectedText').value;
    const audioFile = document.getElementById('audioFile').files[0];

    if (!expectedText.trim()) {
        showAlert('Please enter the expected text', 'warning');
        return;
    }

    if (!audioFile) {
        showAlert('Please select an audio file', 'warning');
        return;
    }

    const submitButton = event.target.querySelector('button[type="submit"]');
    const originalText = submitButton.innerHTML;

    try {
        submitButton.innerHTML = '<span class="loading"></span> Assessing Reading...';
        submitButton.disabled = true;

        const formData = new FormData();
        formData.append('audio_file', audioFile);
        formData.append('text', expectedText);
        formData.append('language', 'en');
        formData.append('grade_level', '3');
        formData.append('assessment_type', 'reading');

        const response = await fetch('/api/v1/audio/assess-reading', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        displayAssessmentResult(data);

    } catch (error) {
        console.error('Error assessing reading:', error);
        showAlert('Error assessing reading. Please try again.', 'danger');
    } finally {
        submitButton.innerHTML = originalText;
        submitButton.disabled = false;
    }
}

// Handle game generation
async function handleGameGeneration(event) {
    event.preventDefault();

    const gameType = document.getElementById('gameType').value;
    const subject = document.getElementById('gameSubject').value;
    const topic = document.getElementById('gameTopic').value;
    const gradeLevel = parseInt(document.getElementById('gameGrade').value);
    const language = document.getElementById('gameLanguage').value;
    const numQuestions = parseInt(document.getElementById('numQuestions').value);

    if (!topic.trim()) {
        showAlert('Please enter a topic', 'warning');
        return;
    }

    const submitButton = event.target.querySelector('button[type="submit"]');
    const originalText = submitButton.innerHTML;

    try {
        submitButton.innerHTML = '<span class="loading"></span> Generating Game...';
        submitButton.disabled = true;

        const response = await fetch('/api/v1/games/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                game_type: gameType,
                subject: subject,
                topic: topic,
                grade_level: gradeLevel,
                language: language,
                difficulty: 'medium',
                num_questions: numQuestions
            })
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        displayGameResult(data);

    } catch (error) {
        console.error('Error generating game:', error);
        showAlert('Error generating game. Please try again.', 'danger');
    } finally {
        submitButton.innerHTML = originalText;
        submitButton.disabled = false;
    }
}

// Handle lesson planning
async function handleLessonPlanning(event) {
    event.preventDefault();

    const subject = document.getElementById('lessonSubject').value;
    const topic = document.getElementById('lessonTopic').value;
    const duration = parseInt(document.getElementById('lessonDuration').value);
    const gradeLevels = Array.from(document.getElementById('lessonGrades').selectedOptions).map(option => parseInt(option.value));
    const language = document.getElementById('lessonLanguage').value;
    const teachingStyle = document.getElementById('teachingStyle').value;

    if (!topic.trim()) {
        showAlert('Please enter a topic', 'warning');
        return;
    }

    if (gradeLevels.length === 0) {
        showAlert('Please select at least one grade level', 'warning');
        return;
    }

    const submitButton = event.target.querySelector('button[type="submit"]');
    const originalText = submitButton.innerHTML;

    try {
        submitButton.innerHTML = '<span class="loading"></span> Creating Lesson Plan...';
        submitButton.disabled = true;

        const response = await fetch('/api/v1/lessons/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                subject: subject,
                topic: topic,
                grade_levels: gradeLevels,
                duration: duration,
                language: language,
                teaching_style: teachingStyle,
                resources_available: ['blackboard', 'chalk', 'textbooks']
            })
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        displayLessonResult(data);

    } catch (error) {
        console.error('Error generating lesson plan:', error);
        showAlert('Error generating lesson plan. Please try again.', 'danger');
    } finally {
        submitButton.innerHTML = originalText;
        submitButton.disabled = false;
    }
}

// Show alert messages
function showAlert(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    // Insert at the top of the current section or body
    const targetElement = currentSection ? 
        document.getElementById(currentSection) : 
        document.querySelector('.container');
    
    targetElement.insertBefore(alertDiv, targetElement.firstChild);
    
    // Auto-dismiss after 5 seconds
    setTimeout(() => {
        if (alertDiv.parentNode) {
            alertDiv.remove();
        }
    }, 5000);
}

// Utility functions
function formatLanguageName(code) {
    const languages = {
        'en': 'English',
        'hi': 'Hindi',
        'mr': 'Marathi',
        'gu': 'Gujarati',
        'ta': 'Tamil',
        'te': 'Telugu',
        'kn': 'Kannada',
        'ml': 'Malayalam',
        'bn': 'Bengali',
        'pa': 'Punjabi',
        'or': 'Odia',
        'as': 'Assamese'
    };
    return languages[code] || code;
}

function formatSubjectName(subject) {
    const subjects = {
        'science': 'Science',
        'mathematics': 'Mathematics',
        'social_studies': 'Social Studies',
        'language': 'Language Arts'
    };
    return subjects[subject] || subject;
}

// Handle worksheet generation
async function handleWorksheetGeneration(event) {
    event.preventDefault();

    const fileInput = document.getElementById('textbookImage');
    const language = document.getElementById('worksheetLanguage').value;
    const grades = Array.from(document.getElementById('targetGrades').selectedOptions).map(option => parseInt(option.value));

    // Get selected difficulty levels
    const difficulties = [];
    if (document.getElementById('diffEasy').checked) difficulties.push('easy');
    if (document.getElementById('diffMedium').checked) difficulties.push('medium');
    if (document.getElementById('diffHard').checked) difficulties.push('hard');

    if (!fileInput.files[0]) {
        showAlert('Please select an image file', 'warning');
        return;
    }

    if (grades.length === 0) {
        showAlert('Please select at least one grade level', 'warning');
        return;
    }

    const submitButton = event.target.querySelector('button[type="submit"]');
    const originalText = submitButton.innerHTML;

    try {
        // Show loading state
        submitButton.innerHTML = '<span class="loading"></span> Analyzing Image...';
        submitButton.disabled = true;

        // Analyze the image
        const formData = new FormData();
        formData.append('file', fileInput.files[0]);

        const analysisResponse = await fetch('/api/v1/multimodal/analyze-textbook', {
            method: 'POST',
            body: formData
        });

        if (!analysisResponse.ok) {
            throw new Error(`Analysis failed: ${analysisResponse.status}`);
        }

        const analysisData = await analysisResponse.json();
        displayAnalysisResult(analysisData);

        // After analysis, request worksheet generation using the same file and selected options
        const worksheetFormData = new FormData();
        worksheetFormData.append('file', fileInput.files[0]);
        worksheetFormData.append('language', language);
        worksheetFormData.append('grade_levels', grades.join(','));
        worksheetFormData.append('difficulty_levels', difficulties.join(','));

        const worksheetResponse = await fetch('/api/v1/multimodal/generate-worksheets', {
            method: 'POST',
            body: worksheetFormData
        });

        if (worksheetResponse.ok) {
            const worksheetData = await worksheetResponse.json();
            displayWorksheets(worksheetData);
        }

    } catch (error) {
        console.error('Error analyzing image:', error);
        showAlert('Error processing image. Please try again.', 'danger');
    } finally {
        // Restore button state
        submitButton.innerHTML = originalText;
        submitButton.disabled = false;
    }
}

// Handle knowledge base queries
async function handleKnowledgeQuery(event) {
    event.preventDefault();

    const question = document.getElementById('studentQuestion').value;
    const language = document.getElementById('questionLanguage').value;
    const grade = parseInt(document.getElementById('studentGrade').value);
    const subject = document.getElementById('questionSubject').value;
    const includeAnalogies = document.getElementById('includeAnalogies').checked;

    if (!question.trim()) {
        showAlert('Please enter a question', 'warning');
        return;
    }

    const submitButton = event.target.querySelector('button[type="submit"]');
    const originalText = submitButton.innerHTML;

    try {
        // Show loading state
        submitButton.innerHTML = '<span class="loading"></span> Finding Answer...';
        submitButton.disabled = true;

        const response = await fetch('/api/v1/knowledge/ask', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                question: question,
                language: language,
                grade_level: grade,
                subject: subject || null,
                include_analogies: includeAnalogies
            })
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        displayKnowledgeResult(data);

    } catch (error) {
        console.error('Error getting answer:', error);
        showAlert('Error getting answer. Please try again.', 'danger');
    } finally {
        // Restore button state
        submitButton.innerHTML = originalText;
        submitButton.disabled = false;
    }
}

// Display analysis result
function displayAnalysisResult(data) {
    const resultDiv = document.getElementById('worksheetResult');
    const analysisDiv = document.getElementById('analysisInfo');

    analysisDiv.innerHTML = `
        <h6>Image Analysis Complete!</h6>
        <p><strong>Subject:</strong> ${data.subject_detected || 'General'}</p>
        <p><strong>Grade Level Detected:</strong> ${data.grade_level_detected || 'Unknown'}</p>
        <p><strong>Main Topic:</strong> ${data.main_topic || 'Educational content'}</p>
        <p><strong>Key Concepts:</strong> ${(data.key_concepts || []).join(', ')}</p>
        <p><strong>Elements Found:</strong> ${(data.detected_elements || []).join(', ')}</p>
    `;

    resultDiv.style.display = 'block';
    resultDiv.scrollIntoView({ behavior: 'smooth' });
}

// Display generated worksheets
function displayWorksheets(data) {
    const worksheetContainer = document.getElementById('worksheetList');
    if (!worksheetContainer) return;

    worksheetContainer.innerHTML = '';
    const items = data.worksheets || [];
    items.slice(0, 6).forEach((w) => {
        const col = document.createElement('div');
        col.className = 'col-md-6 mb-3';
        col.innerHTML = `
            <div class="card h-100">
              <div class="card-body">
                <h6>Grade ${w.grade_level} • ${w.difficulty}</h6>
                <pre style="white-space: pre-wrap">${w.content}</pre>
              </div>
            </div>`;
        worksheetContainer.appendChild(col);
    });
}

// Display TTS result
function displayTTSResult(data) {
    const resultDiv = document.getElementById('ttsResult');
    const audioSource = document.getElementById('audioSource');

    audioSource.src = data.audio_url;
    resultDiv.style.display = 'block';
    resultDiv.scrollIntoView({ behavior: 'smooth' });
}

// Display assessment result
function displayAssessmentResult(data) {
    const resultDiv = document.getElementById('assessmentResult');
    const overallScore = document.getElementById('overallScore');
    const feedback = document.getElementById('feedback');
    const suggestions = document.getElementById('suggestions');

    overallScore.textContent = data.score || 'N/A';
    feedback.textContent = data.feedback || 'Assessment completed';

    suggestions.innerHTML = '';
    if (data.suggestions) {
        data.suggestions.forEach(suggestion => {
            const li = document.createElement('li');
            li.textContent = suggestion;
            suggestions.appendChild(li);
        });
    }

    resultDiv.style.display = 'block';
    resultDiv.scrollIntoView({ behavior: 'smooth' });
}

// Display game result
function displayGameResult(data) {
    const resultDiv = document.getElementById('gameResult');
    const gameTitle = document.getElementById('gameTitle');
    const gameInstructions = document.getElementById('gameInstructions');
    const gameContent = document.getElementById('gameContent');

    const game = data.game || data;

    gameTitle.textContent = game.title || 'Educational Game';
    gameInstructions.textContent = game.instructions || 'Follow the game rules and have fun learning!';

    // Display game content based on type
    let contentHTML = '';
    if (game.questions) {
        contentHTML = '<h6>Questions:</h6>';
        game.questions.slice(0, 3).forEach((q, index) => {
            contentHTML += `<p><strong>Q${index + 1}:</strong> ${q.question}</p>`;
        });
        contentHTML += `<p><em>Total: ${game.questions.length} questions</em></p>`;
    } else if (game.problems) {
        contentHTML = '<h6>Math Problems:</h6>';
        game.problems.slice(0, 3).forEach((p, index) => {
            contentHTML += `<p><strong>Problem ${index + 1}:</strong> ${p.question}</p>`;
        });
        contentHTML += `<p><em>Total: ${game.problems.length} problems</em></p>`;
    } else {
        contentHTML = '<p>Game generated successfully! Ready to play.</p>';
    }

    gameContent.innerHTML = contentHTML;
    resultDiv.style.display = 'block';
    resultDiv.scrollIntoView({ behavior: 'smooth' });
}

// Display lesson plan result
function displayLessonResult(data) {
    const resultDiv = document.getElementById('lessonResult');
    const lessonTitle = document.getElementById('lessonTitle');
    const lessonObjectives = document.getElementById('lessonObjectives');
    const lessonActivities = document.getElementById('lessonActivities');
    const lessonResources = document.getElementById('lessonResources');
    const lessonAssessments = document.getElementById('lessonAssessments');

    const lesson = data.lesson_plan || data;

    lessonTitle.textContent = lesson.title || 'Lesson Plan';

    // Display objectives
    lessonObjectives.innerHTML = '';
    if (lesson.learning_objectives) {
        lesson.learning_objectives.forEach(objective => {
            const li = document.createElement('li');
            li.textContent = objective;
            lessonObjectives.appendChild(li);
        });
    }

    // Display activities
    lessonActivities.innerHTML = '';
    if (lesson.activities) {
        lesson.activities.forEach(activity => {
            const activityDiv = document.createElement('div');
            activityDiv.className = 'mb-2 p-2 border rounded';
            activityDiv.innerHTML = `
                <strong>${activity.name}</strong> (${activity.duration || 'N/A'} min)<br>
                <small>${activity.description || ''}</small>
            `;
            lessonActivities.appendChild(activityDiv);
        });
    }

    // Display resources
    lessonResources.innerHTML = '';
    if (lesson.required_resources) {
        const resources = lesson.required_resources.required || lesson.required_resources;
        if (Array.isArray(resources)) {
            resources.forEach(resource => {
                const li = document.createElement('li');
                li.textContent = resource;
                lessonResources.appendChild(li);
            });
        }
    }

    // Display assessments
    lessonAssessments.innerHTML = '';
    if (lesson.assessment_methods) {
        lesson.assessment_methods.forEach(assessment => {
            const li = document.createElement('li');
            li.textContent = assessment.name || assessment.type || assessment;
            lessonAssessments.appendChild(li);
        });
    }

    resultDiv.style.display = 'block';
    resultDiv.scrollIntoView({ behavior: 'smooth' });
}

// Display knowledge result
function displayKnowledgeResult(data) {
    const resultDiv = document.getElementById('knowledgeResult');
    const answerText = document.getElementById('answerText');
    const analogiesSection = document.getElementById('analogiesSection');
    const analogiesList = document.getElementById('analogiesList');
    const relatedTopics = document.getElementById('relatedTopics');
    const topicsList = document.getElementById('topicsList');

    // Display answer
    answerText.textContent = data.answer;

    // Display analogies if available
    if (data.analogies && data.analogies.length > 0) {
        analogiesList.innerHTML = '';
        data.analogies.forEach(analogy => {
            const li = document.createElement('li');
            li.textContent = analogy;
            analogiesList.appendChild(li);
        });
        analogiesSection.style.display = 'block';
    } else {
        analogiesSection.style.display = 'none';
    }

    // Display related topics if available
    if (data.related_topics && data.related_topics.length > 0) {
        topicsList.innerHTML = '';
        data.related_topics.forEach(topic => {
            const span = document.createElement('span');
            span.className = 'badge bg-secondary me-2';
            span.textContent = topic;
            topicsList.appendChild(span);
        });
        relatedTopics.style.display = 'block';
    } else {
        relatedTopics.style.display = 'none';
    }

    resultDiv.style.display = 'block';
    resultDiv.scrollIntoView({ behavior: 'smooth' });
}

// Show audio features section
function showAudioFeatures() {
    hideAllSections();
    document.getElementById('audio-features').style.display = 'block';
    currentSection = 'audio-features';
}

// Show educational games section
function showEducationalGames() {
    hideAllSections();
    document.getElementById('educational-games').style.display = 'block';
    currentSection = 'educational-games';
}

// Show lesson planner section
function showLessonPlanner() {
    hideAllSections();
    document.getElementById('lesson-planner').style.display = 'block';
    currentSection = 'lesson-planner';
}

// Export functions for global access
window.showContentGeneration = showContentGeneration;
window.showWorksheetCreator = showWorksheetCreator;
window.showKnowledgeBase = showKnowledgeBase;
window.showVisualAids = showVisualAids;
window.showAudioFeatures = showAudioFeatures;
window.showEducationalGames = showEducationalGames;
window.showLessonPlanner = showLessonPlanner;
