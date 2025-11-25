#!/bin/bash
# Monitor the progress of circuitousness analysis

echo "=================================================="
echo "Circuitousness Analysis Progress Monitor"
echo "=================================================="
echo ""

while true; do
    # Check if results file exists
    if [ -f "results/circuitous_scores_2020.csv" ]; then
        # Count processed files
        PROCESSED=$(wc -l < results/circuitous_scores_2020.csv)
        PROCESSED=$((PROCESSED - 1))  # Subtract header

        # Calculate percentage
        TOTAL=6851
        PERCENT=$((PROCESSED * 100 / TOTAL))

        # Get timestamp
        TIMESTAMP=$(date "+%Y-%m-%d %H:%M:%S")

        echo "[$TIMESTAMP] Processed: $PROCESSED / $TOTAL ($PERCENT%)"

        # Show last few successful results
        if [ $PROCESSED -gt 0 ]; then
            echo "Latest results:"
            tail -3 results/circuitous_scores_2020.csv | column -t -s,
        fi
    else
        echo "Waiting for results file to be created..."
    fi

    echo ""
    sleep 30  # Update every 30 seconds
done
