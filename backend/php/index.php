<?php
header('Content-Type: application/json');

echo json_encode([
    'ok' => true,
    'service' => 'buck-php',
    'modelConfigured' => (bool) getenv('MODEL_API_URL'),
]);
